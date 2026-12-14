import os 
from dataclasses import dataclass #ayarlari duzenli ve degistirilmez yap 
from dotenv import load_dotenv #.env dosyasini aktarir 

load_dotenv()#env dosyasini okutur 

@dataclass(frozen = True)#calisma ayarlarinin degistirilmesmesini set eder
class AppConfig: 
    omniroute_base_url : str#omniroute dan gelecek openai api adresi 
    omniroute_api_key : str 
    omniroute_model : str #kullanilack modelin adi 
    max_validation_retires : int = 2 #pydantic sema hatasinda kac kere semanin tekrar denenecegini yazdirir
    max_chat_history: int = 10
    log_level: str = "INFO"

def _parse_positive_int(env_name:str, default: int) ->int :
    #degiskenin sayisal degerini okur , gerekirse varsayilana gecer 
    raw_value = os.getenv(env_name, str(default)).strip()
    try:
        parsed = int(raw_value)
        return parsed if parsed >= 0 else default
    except ValueError:
        return default 

def get_config() -> AppConfig:
   
        base_url = os.getenv("OMNIROUTE_BASE_URL","https://localhost:20128/v1").strip()
        api_key = os.getenv("OMNIROUTE_API_KEY").strip()
        model = os.getenv("OMNIROUTE_MODEL","auto").strip()
        #baglanti linkleri bos donerse error donsun 
        if not base_url:
           raise ValueError("OMNIROUTE_BASE_URL url bos kontrol et")
        if not api_key:
            raise ValueError("OMNIROUTE_API_KEY .env dosyasini kontrol et key bosa dusmus olabilir")
        if not model: 
            raise ValueError("OMNOROUTE_MODEL bos donmus")
        #dogrulanmis ayarlari app config olarak dondurur
        return AppConfig(
            omniroute_base_url = base_url,
            omniroute_api_key = api_key,
            omniroute_model = model,
            max_validation_retires = _parse_positive_int("MAX_VALIDATION_RETRIES",2),
            max_chat_history = _parse_positive_int("MAX_CHAT_HISTORY",10),
            log_level = os.getenv("LOG_LEVEL","INFO").strip().upper() or "INFO",
        )

