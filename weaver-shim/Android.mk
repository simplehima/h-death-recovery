LOCAL_PATH := $(call my-dir)

include $(CLEAR_VARS)
LOCAL_MODULE := hdeath-weaver-shim
LOCAL_MODULE_TAGS := optional
LOCAL_SRC_FILES := weaver_shim.cpp
LOCAL_CFLAGS := -Wall -Wno-unused-parameter
LOCAL_SHARED_LIBRARIES := android.hardware.weaver@1.0 android.hardware.weaver-V1-ndk_platform \
    libbase libbinder_ndk libhidlbase libutils liblog
LOCAL_MODULE_PATH := $(TARGET_RECOVERY_ROOT_OUT)/system/bin
LOCAL_FORCE_STATIC_EXECUTABLE := false
include $(BUILD_EXECUTABLE)
