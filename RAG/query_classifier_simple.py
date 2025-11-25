"""
Simple Query Classifier - Works offline without HuggingFace dependencies
Falls back to keyword-based classification when embeddings are unavailable
"""

class QueryClassifier:
    def __init__(self):
        print("🔄 Initializing Simple Query Classifier (offline mode)")
        
        # Define keywords for different categories
        self.keywords = {
            'general': [
                'light', 'lights', 'lamp', 'bulb', 'led',
                'on', 'off', 'turn', 'switch', 'toggle',
                'bright', 'dim', 'brightness',
                'temperature', 'temp', 'hot', 'cold', 'degrees',
                'room', 'inside', 'indoor', 'celsius', 'fahrenheit'
            ],
            'specific': [
                'weather', 'outside', 'outdoor', 'forecast',
                'time', 'clock', 'date', 'calendar',
                'news', 'music', 'volume', 'song', 'play'
            ]
        }
        
        print("✅ Simple Query Classifier ready!")
    
    def classify_query(self, query: str) -> str:
        """
        Classify query as 'general' or 'specific' using keyword matching
        
        Args:
            query (str): The user's query
            
        Returns:
            str: 'general' for smart home controls, 'specific' for other queries
        """
        if not query:
            return 'general'
        
        query_lower = query.lower()
        
        # Check for general keywords (smart home controls like lights)
        general_score = 0
        for keyword in self.keywords['general']:
            if keyword in query_lower:
                general_score += 1
        
        # Check for specific keywords (weather, time, etc.)
        specific_score = 0
        for keyword in self.keywords['specific']:
            if keyword in query_lower:
                specific_score += 1
        
        # Return the category with higher score
        if specific_score > general_score:
            return 'specific'
        else:
            return 'general'  # Default to general for smart home controls
