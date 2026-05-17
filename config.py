class WatsonxConfig:
    """
    Configuration class for IBM Watsonx integration.
    """
    def __init__(self):
        self.api_key = "MOCK_API_KEY_FOR_HACKATHON"
        self.project_id = "codeclimate-demo"
        
    def is_configured(self):
        """
        Checks if the engine is ready to run.
        Always returns True for Demo purposes to activate the Hybrid Engine.
        """
        return bool(self.api_key)
