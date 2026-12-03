// H-Death Recovery: serve HIDL android.hardware.weaver@1.0::IWeaver/default
// by forwarding to the phone's AIDL android.hardware.weaver.IWeaver/default (hermesd).
#include <aidl/android/hardware/weaver/IWeaver.h>
#include <android-base/logging.h>
#include <android/binder_manager.h>
#include <android/binder_process.h>
#include <android/hardware/weaver/1.0/IWeaver.h>
#include <hidl/HidlTransportSupport.h>
#include <unistd.h>

using ::android::sp;
using ::android::hardware::hidl_vec;
using ::android::hardware::Return;
using ::android::hardware::Void;
using namespace ::android::hardware::weaver::V1_0;
using AidlWeaver = ::aidl::android::hardware::weaver::IWeaver;

static std::shared_ptr<AidlWeaver> getAidl() {
    static const std::string name = std::string(AidlWeaver::descriptor) + "/default";
    for (int i = 0; i < 60; i++) {
        AIBinder* b = AServiceManager_checkService(name.c_str());
        if (b) return AidlWeaver::fromBinder(ndk::SpAIBinder(b));
        usleep(500000);
    }
    return nullptr;
}

struct Shim : public IWeaver {
    std::shared_ptr<AidlWeaver> w;
    explicit Shim(std::shared_ptr<AidlWeaver> w) : w(std::move(w)) {}

    Return<void> getConfig(getConfig_cb cb) override {
        ::aidl::android::hardware::weaver::WeaverConfig c;
        auto s = w->getConfig(&c);
        WeaverConfig out{};
        if (!s.isOk()) { LOG(ERROR) << "getConfig: " << s.getDescription(); cb(WeaverStatus::FAILED, out); return Void(); }
        out.slots = c.slots; out.keySize = c.keySize; out.valueSize = c.valueSize;
        LOG(INFO) << "getConfig slots=" << c.slots << " key=" << c.keySize << " val=" << c.valueSize;
        cb(WeaverStatus::OK, out);
        return Void();
    }
    Return<WeaverStatus> write(uint32_t slot, const hidl_vec<uint8_t>& key, const hidl_vec<uint8_t>& value) override {
        auto s = w->write(slot, std::vector<uint8_t>(key.begin(), key.end()),
                          std::vector<uint8_t>(value.begin(), value.end()));
        if (!s.isOk()) { LOG(ERROR) << "write: " << s.getDescription(); return WeaverStatus::FAILED; }
        return WeaverStatus::OK;
    }
    Return<void> read(uint32_t slot, const hidl_vec<uint8_t>& key, read_cb cb) override {
        ::aidl::android::hardware::weaver::WeaverReadResponse r;
        auto s = w->read(slot, std::vector<uint8_t>(key.begin(), key.end()), &r);
        WeaverReadResponse out{};
        if (s.isOk()) {
            out.timeout = (uint32_t)r.timeout;
            out.value = r.value;
            cb(WeaverReadStatus::OK, out);
            return Void();
        }
        WeaverReadStatus st = WeaverReadStatus::FAILED;
        if (s.getExceptionCode() == EX_SERVICE_SPECIFIC) {
            switch (s.getServiceSpecificError()) {
                case AidlWeaver::STATUS_INCORRECT_KEY: st = WeaverReadStatus::INCORRECT_KEY; break;
                case AidlWeaver::STATUS_THROTTLE: st = WeaverReadStatus::THROTTLE; break;
                default: break;
            }
        }
        LOG(WARNING) << "read slot " << slot << " status " << (int)st << ": " << s.getDescription();
        cb(st, out);
        return Void();
    }
};

int main() {
    android::base::SetDefaultTag("hdeath-weaver");
    ABinderProcess_setThreadPoolMaxThreadCount(0);
    auto w = getAidl();
    if (!w) { LOG(FATAL) << "AIDL IWeaver not found"; }
    android::hardware::configureRpcThreadpool(2, false);
    sp<Shim> s = new Shim(w);
    if (s->registerAsService("default") != android::OK) LOG(FATAL) << "HIDL register failed";
    LOG(INFO) << "HIDL weaver shim up";
    android::hardware::joinRpcThreadpool();
    return 1;
}
