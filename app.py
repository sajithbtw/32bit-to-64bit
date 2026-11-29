import io, json, os
from flask import Flask, jsonify, render_template, request, send_file
from werkzeug.utils import secure_filename
from analyzer import analyze_apk, AnalysisError
MAX_UPLOAD=int(os.environ.get("MAX_UPLOAD_MB","200"))*1024*1024
app=Flask(__name__); app.secret_key=os.environ.get("SECRET_KEY","development-only-change-me")
app.config["MAX_CONTENT_LENGTH"]=MAX_UPLOAD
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
    if request.method=="GET": return render_template("index.html")
    try: return render_template("index.html",report=get_report())
    except AnalysisError as e: return render_template("index.html",error=str(e)),400
@app.get("/health")
def health(): return jsonify(status="ok")
@app.post("/api/analyze")
def api_analyze():
    try: return jsonify(get_report())
    except AnalysisError as e: return jsonify(error=str(e)),400
@app.post("/api/analyze.json")
def download_report():
    try: report=get_report()
    except AnalysisError as e: return jsonify(error=str(e)),400
    raw=json.dumps(report,indent=2).encode()
    return send_file(io.BytesIO(raw),mimetype="application/json",as_attachment=True,download_name="apk-report.json")
if __name__=="__main__": app.run(host="127.0.0.1",port=int(os.environ.get("PORT",5000)),debug=False)
