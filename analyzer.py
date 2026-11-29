import hashlib, io, re, struct, zipfile
from collections import Counter
ANDROID_NS="{http://schemas.android.com/apk/res/android}"
class AnalysisError(ValueError): pass
ABI_MACHINE={"armeabi-v7a":"ARM","arm64-v8a":"AArch64","x86":"x86","x86_64":"x86-64"}
def elf_info(b):
    if len(b)<20 or b[:4]!=b"\x7fELF": return None
    cls={1:"32-bit",2:"64-bit"}.get(b[4],"unknown")
    endian="<" if b[5]==1 else ">" if b[5]==2 else None
    if not endian: return {"class":cls,"machine":"unknown","valid":False}
    mid=struct.unpack(endian+"H",b[18:20])[0]
    return {"class":cls,"machine":{3:"x86",40:"ARM",62:"x86-64",183:"AArch64",243:"RISC-V"}.get(mid,f"EM_{mid}"),"valid":True}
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
        details=[]; invalid=[]; mismatches=[]
        for p in libs[:500]:
          try: e=elf_info(z.read(p)[:64])
          except Exception: e=None
          abi=p.split("/")[1]; details.append({"path":p,"abi_folder":abi,"elf":e})
          if e is None: invalid.append(p)
          elif e["valid"] and abi in ABI_MACHINE and e["machine"]!=ABI_MACHINE[abi]: mismatches.append({"path":p,"folder":abi,"elf_machine":e["machine"]})
        low=[n.lower() for n in names]; engines=[]
        if any("libunity.so" in n for n in low) or any("assets/bin/data" in n for n in low): engines.append("Unity (likely)")
        if any("libue4.so" in n or "libunreal.so" in n for n in low): engines.append("Unreal Engine (likely)")
        if any("libgodot" in n for n in low): engines.append("Godot (likely)")
        manifest_raw=z.read("AndroidManifest.xml")
        manifest={"present":True,"format":"plain XML" if manifest_raw.lstrip().startswith(b"<") else "binary Android XML","package":None,"min_sdk":None,"target_sdk":None,"debuggable":None}
        if manifest["format"]=="plain XML":
          import xml.etree.ElementTree as ET
          try:
            root=ET.fromstring(manifest_raw); sdk=root.find("uses-sdk"); app=root.find("application")
            manifest.update(package=root.attrib.get("package"),min_sdk=sdk.attrib.get(ANDROID_NS+"minSdkVersion") if sdk is not None else None,target_sdk=sdk.attrib.get(ANDROID_NS+"targetSdkVersion") if sdk is not None else None,debuggable=app.attrib.get(ANDROID_NS+"debuggable") if app is not None else None)
          except ET.ParseError: pass
        notes=[]
        if "arm64-v8a" in abis: status="ARM64 libraries detected"; notes.append("ARM64 native libraries are present; runtime compatibility still needs testing.")
        elif "armeabi-v7a" in abis: status="32-bit ARM only"; notes.append("No ARM64 native library folder was found. Native 32-bit machine code cannot be converted by renaming files.")
        elif libs: status="Native libraries found; ABI needs review"; notes.append("Native libraries exist, but no standard ARM ABI folder was detected.")
        else: status="No native libraries detected"; notes.append("No packaged .so files found; Java/Kotlin-only apps may not need an ABI port.")
        if invalid: notes.append(f"{len(invalid)} native library file(s) do not have a valid ELF header.")
        if mismatches: notes.append(f"{len(mismatches)} library path(s) have an ABI-folder/ELF-machine mismatch.")
        if manifest["format"]=="binary Android XML": notes.append("Manifest uses Android binary XML; metadata fields are not decoded in this lightweight build.")
        notes.append("Static inspection only. APK code is never executed, patched, translated or re-signed.")
        next_steps=[]
        if "armeabi-v7a" in abis and "arm64-v8a" not in abis: next_steps=["Obtain the original game source and native dependency source, or an official ARM64 build.","Build every native dependency for arm64-v8a with the Android NDK.","Update the game engine/plugin integrations and test on an ARM64-only device.","Package and sign a new APK using the original publisher's authorized signing setup."]
        else: next_steps=["Install-test on the target Android version and device ABI.","Review native crash logs and graphics/runtime dependencies.","For a true port, rebuild native dependencies for arm64-v8a from source."]
        return {"filename":filename,"size_bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"status":status,"abi_folders":abis,"native_library_count":len(libs),"native_libraries":details,"invalid_elf_files":invalid,"abi_mismatches":mismatches,"dex_files":dex,"dex_count":len(dex),"engine_hints":engines,"manifest":manifest,"notes":notes,"next_steps":next_steps,"archive_file_count":len(names),"largest_files":[{"path":i.filename,"size_bytes":i.file_size} for i in sorted(infos,key=lambda x:x.file_size,reverse=True)[:10] if not i.is_dir()]}
    except zipfile.BadZipFile: raise AnalysisError("The APK archive is damaged.")
