#include <jni.h>

// Replace this starter JNI entry point with the app's actual native interface.
// This file intentionally contains no game-specific implementation.
extern "C" JNIEXPORT jstring JNICALL
Java_com_example_porting_MainActivity_stringFromJNI(JNIEnv* env, jobject) {
    return env->NewStringUTF("ARM64 native build starter");
}
