import io, zipfile, pytest
from analyzer import analyze_apk, AnalysisError
def make(files):
 b=io.BytesIO()
 with zipfile.ZipFile(b,"w",zipfile.ZIP_DEFLATED) as z:
  for k,v in files.items(): z.writestr(k,v)
 return b.getvalue()
def test_rejects_non_zip():
 with pytest.raises(AnalysisError): analyze_apk(b"nope")
def test_arm32():
 r=analyze_apk(make({"AndroidManifest.xml":b"binary","lib/armeabi-v7a/libgame.so":b"bad"}))
 assert r["status"]=="32-bit ARM only"
def test_arm64():
 r=analyze_apk(make({"AndroidManifest.xml":b"binary","lib/arm64-v8a/libgame.so":b"bad"}))
 assert "arm64-v8a" in r["abi_folders"]
def test_manifest_required():
 with pytest.raises(AnalysisError): analyze_apk(make({"classes.dex":b"fake"}))
