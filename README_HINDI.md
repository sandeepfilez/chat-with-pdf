# Chat with PDF — Hindi Setup Notes

यह प्रोजेक्ट PDF से टेक्स्ट निकालता है, सवाल के अनुसार जरूरी हिस्से खोजता है और Ollama के लोकल AI मॉडल से जवाब बनाता है।

## चलाने के चरण

1. Ollama इंस्टॉल करें: https://ollama.com/download
2. PowerShell में चलाएं: `ollama pull qwen2.5:7b`
3. प्रोजेक्ट फ़ोल्डर खोलें।
4. Virtual environment बनाएं: `python -m venv .venv`
5. Activate करें: `.venv\\Scripts\\Activate.ps1`
6. Packages इंस्टॉल करें: `python -m pip install -r requirements.txt`
7. ऐप चलाएं: `streamlit run app.py`

ब्राउज़र में सामान्यतः `http://localhost:8501` खुलेगा।

**ध्यान दें:** यह शुरुआती संस्करण text-based PDF के लिए है। स्कैन की हुई PDF के लिए OCR सुविधा बाद में जोड़ी जा सकती है।
