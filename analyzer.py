import hashlib, io, re, struct, zipfile
import xml.etree.ElementTree as ET
ANDROID_NS="{http://schemas.android.com/apk/res/android}"
class AnalysisError(ValueError): pass

def elf_info(b):
    if len(b)<20 or b[:4]!=b"\x7fELF": return None
    cls={1:"32-bit",2:"64-bit"}.get(b[4],"unknown")
    endian="<" if b[5]==1 else ">" if b[5]==2 else None
    if not endian: return {"class":cls,"machine":"unknown","valid":False}
    mid=struct.unpack(endian+"H",b[18:20])[0]
    return {"class":cls,"machine":{3:"x86",40:"ARM",62:"x86-64",183:"AArch64",243:"RISC-V"}.get(mid,f"EM_{mid}"),"valid":True}

def manifest_info(z):
    raw=z.read("AndroidManifest.xml")
    if raw.lstrip().startswith(b"<"):
        try:
            root=ET.fromstring(raw); sdk=root.find("uses-sdk"); app=root.find("application")
            return {"present":True,"format":"plain XML","package":root.attrib.get("package"),
             "min_sdk":sdk.attrib.get(ANDROID_NS+"minSdkVersion") if sdk is not None else None,
             "target_sdk":sdk.attrib.get(ANDROID_NS+"targetSdkVersion") if sdk is not None else None,
             "debuggable":app.attrib.get(ANDROID_NS+"debuggable") if app is not None else None}
        except ET.ParseError: pass
    return {"present":True,"format":"binary Android XML","package":None,"min_sdk":None,"target_sdk":None,"debuggable":None}

def analyze_apk(data,filename="upload.apk"):
    if not data: raise AnalysisError("The uploaded file is empty.")
    if not zipfile.is_zipfile(io.BytesIO(data)): raise AnalysisError("Not a valid APK/ZIP archive.")
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            infos=z.infolist()
            if len(infos)>20000: raise AnalysisError("Too many archive entries.")
            if sum(i.file_size for i in infos)>1024*1024*1024: raise AnalysisError("Uncompressed archive exceeds safety limit.")
            for i in infos:
                if i.file_size and not i.compress_size: raise AnalysisError("Suspicious archive entry.")
                if i.compress_size and i.file_size/i.compress_size>250: raise AnalysisError("Archive compression ratio too high.")
            names=[i.filename for i in infos if not i.is_dir()]
            if "AndroidManifest.xml" not in names: raise AnalysisError("AndroidManifest.xml missing; this may not be an APK.")
            libs=sorted(n for n in names if n.startswith("lib/") and n.endswith(".so"))
            abis=sorted({n.split("/")[1] for n in libs if len(n.split("/"))>=3})
            dex=sorted(n for n in names if re.fullmatch(r"classes(\d*)\.dex",n))
            details=[]
            for p in libs[:300]:
                try: e=elf_info(z.read(p)[:64])
                except Exception: e=None
                details.append({"path":p,"abi_folder":p.split("/")[1],"elf":e})
            low=[n.lower() for n in names]; engines=[]
            if any("libunity.so" in n for n in low) or any("assets/bin/data" in n for n in low): engines.append("Unity (likely)")
            if any("libue4.so" in n or "libunreal.so" in n for n in low): engines.append("Unreal Engine (likely)")
            if any("libgodot" in n for n in low): engines.append("Godot (likely)")
            notes=[]
            if "arm64-v8a" in abis:
                status="ARM64 libraries detected"; notes.append("ARM64 libraries are present, but this alone does not guarantee the game will run.")
            elif "armeabi-v7a" in abis:
                status="32-bit ARM only"; notes += ["Only 32-bit ARM native libraries were detected.","If this Android build has no 32-bit runtime, use an official ARM64 build or port native code from source. Renaming libraries cannot convert machine code."]
            elif libs:
                status="Unrecognized native ABI"; notes.append("Native libraries exist, but no standard ARM ABI folder was recognized.")
            else:
                status="No native libraries detected"; notes.append("No .so libraries found; this may be Java/Kotlin-only or load native code dynamically.")
            manifest=manifest_info(z)
            if not manifest.get("min_sdk"): notes.append("Manifest is binary XML; SDK values are not decoded by this lightweight analyzer.")
            notes.append("Static inspection only: the APK is not executed, patched, translated or re-signed.")
            return {"filename":filename,"size_bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"status":status,
             "abi_folders":abis,"native_library_count":len(libs),"native_libraries":details,"dex_files":dex,"dex_count":len(dex),
             "engine_hints":engines,"manifest":manifest,"notes":notes,
             "next_steps":["Check the exact installation error and device ABI list.","If ARM64 libraries are absent, obtain an official ARM64 build or rebuild native code from source.","If ARM64 libraries exist, investigate SDK, signing, graphics and runtime errors separately."]}
    except zipfile.BadZipFile: raise AnalysisError("The APK archive is damaged.")
