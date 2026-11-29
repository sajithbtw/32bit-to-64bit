# APK Compat Lab

Static Android APK compatibility analyzer. Upload an APK to inspect ABI folders, native ELF libraries, DEX files, manifest metadata and likely game engines.

## Important limitation
This project cannot translate 32-bit native machine code into 64-bit code. A real ARM64 port requires source code and ARM64 builds of native dependencies, or an official ARM64 APK. Renaming ABI folders or editing the manifest does not convert binaries.

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000.

## API
`curl -F "apk=@game.apk" http://127.0.0.1:5000/api/analyze`
