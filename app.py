import io, json, os, zipfile
from flask import Flask, jsonify, render_template, request, send_file
from werkzeug.utils import secure_filename
from analyzer import analyze_apk, AnalysisError
MAX_UPLOAD=int(os.environ.get("MAX_UPLOAD_MB","200"))*1024*1024
app=Flask(__name__)
app.config["MAX_CONTENT_LENGTH"]=MAX_UPLOAD
app.config["MAX_UPLOAD_MB"]=MAX_UPLOAD//(1024*1024)
@app.errorhandler(413)
def too_large(_): return render_template("index.html",error=f"Upload exceeds {MAX_UPLOAD//(1024*1024)} MB."),413
def get_report():
    f=request.files.get("apk")
    if not f or not f.filename: raise AnalysisError("Choose an APK file.")
    name=secure_filename(f.filename)
    if not name.lower().endswith(".apk"): raise AnalysisError("Only .apk files are accepted.")
    data=f.read(MAX_UPLOAD+1)
    if len(data)>MAX_UPLOAD: raise AnalysisError("APK exceeds upload limit.")
    return analyze_apk(data,name)
@app.route("/",methods=["GET","POST"])
def index():
    if request.method=="GET": return render_template("index.html",max_upload=app.config["MAX_UPLOAD_MB"])
    try: return render_template("index.html",report=get_report(),max_upload=app.config["MAX_UPLOAD_MB"])
    except AnalysisError as e: return render_template("index.html",error=str(e),max_upload=app.config["MAX_UPLOAD_MB"]),400
@app.get("/health")
def health(): return jsonify(status="ok",service="APK Compat Lab")
@app.post("/api/analyze")
def api_analyze():
    try: return jsonify(get_report())
    except AnalysisError as e: return jsonify(error=str(e)),400
@app.post("/api/analyze.json")
def download_report():
    try: report=get_report()
    except AnalysisError as e: return jsonify(error=str(e)),400
    raw=json.dumps(report,indent=2).encode()
    return send_file(io.BytesIO(raw),mimetype="application/json",as_attachment=True,download_name="apk-compat-report.json")
@app.get("/porting-kit.zip")
def porting_kit():
    files={
      "README.md":"ARM64 Porting Starter Kit\\n\\nRequires original source code and ARM64-compatible native dependencies. This is a starter template, not an APK binary translator. See PORTING_GUIDE.md in the repository.\\n",
      "settings.gradle":"pluginManagement { repositories { google(); mavenCentral(); gradlePluginPortal() } }\\ndependencyResolutionManagement { repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS); repositories { google(); mavenCentral() } }\\nrootProject.name = 'ARM64PortStarter'\\ninclude ':app'\\n",
      "build.gradle":"plugins { id 'com.android.application' version '8.7.3' apply false }\\n",
      "app/build.gradle":"plugins { id 'com.android.application' version '8.7.3' }\\nandroid { namespace 'com.example.porting'; compileSdk 35; defaultConfig { applicationId 'com.example.porting'; minSdk 23; targetSdk 35; ndk { abiFilters 'arm64-v8a' }; externalNativeBuild { cmake { cppFlags '-std=c++17' } } }; externalNativeBuild { cmake { path 'src/main/cpp/CMakeLists.txt' } } }\\n",
      "app/src/main/cpp/CMakeLists.txt":"cmake_minimum_required(VERSION 3.22.1)\\nproject(game_native_port LANGUAGES C CXX)\\nadd_library(game_native SHARED src/main/cpp/native-lib.cpp)\\ntarget_compile_features(game_native PRIVATE cxx_std_17)\\n",
      "app/src/main/cpp/native-lib.cpp":'#include <jni.h>\\nextern "C" JNIEXPORT jstring JNICALL Java_com_example_porting_MainActivity_stringFromJNI(JNIEnv* env, jobject) { return env->NewStringUTF("ARM64 native build starter"); }\\n',
      "PORTING_NOTES.md":"Replace the sample JNI code with your actual source. Rebuild every native dependency for arm64-v8a. Never rename a 32-bit .so file to claim it is 64-bit. You need rights to the source and signing key to ship a modified game."
    }
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,"w",zipfile.ZIP_DEFLATED) as z:
        for path,content in files.items(): z.writestr(path,content)
    buf.seek(0)
    return send_file(buf,mimetype="application/zip",as_attachment=True,download_name="ARM64-Porting-Starter.zip")
if __name__=="__main__": app.run(host="0.0.0.0",port=int(os.environ.get("PORT",5000)),debug=False)
