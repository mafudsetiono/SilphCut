from pydantic_settings import BaseSettings

class FeatureFlags(BaseSettings):
    enable_local_llm: bool = False
    
    class Config:
        env_prefix = "FF_"
        
feature_flags = FeatureFlags()
