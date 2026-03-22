import wikipedia
from duckduckgo_search import DDGS

class Tool: 
    def __init__(self, name):
        self.name = name

class WikiSearch(Tool):
    def __init__(self, name="WikiSearch"):
        super().__init__(name)
        
    def run(self, query):
        try:
            page = wikipedia.page(query, auto_suggest=False)
            return page.content[:500]
        except wikipedia.exceptions.PageError:
            return "Page not found"
        except wikipedia.exceptions.DisambiguationError as e:
            return f"Disambiguation error: {e.options}"

class WebSearch(Tool):
    def __init__(self, name="Web Search"):
        super().__init__(name)
        
    def run(self, query):
        try:
            results = DDGS().text(query, max_results=3)
            
            if not results:
                return "No useful web results found."
                
            formatted_results = []
            for res in results:
                formatted_results.append(f"Title: {res['title']}\nSnippet: {res['body']}\nURL: {res['href']}")
                
            return "\n\n".join(formatted_results)
            
        except Exception as e:
            return f"Error: {e}"

class Calculator(Tool):
    def __init__(self, name="Calculator"):
        super().__init__(name)
        
    def run(self, query):
        try:
            query = query.replace(" ", "")
            
            if "+" in query:
                return self.add(query)
            elif "-" in query:
                return self.subtract(query)
            elif "*" in query:
                return self.multiply(query)
            elif "/" in query:
                return self.divide(query)
            else:
                return "Invalid query: No supported operator (+, -, *, /) found."
        except ValueError:
            return "Error: Could not convert parameters to numbers."
        except Exception as e:
            return f"Error: {e}"      

    def add(self, query):
        a, b = query.split("+")
        return float(a) + float(b)
    
    def subtract(self, query):
        a, b = query.split("-")
        return float(a) - float(b)
    
    def multiply(self, query):
        a, b = query.split("*")
        return float(a) * float(b)
    
    def divide(self, query):
        a, b = query.split("/")
        if float(b) == 0:
            return "Error: Division by zero is not allowed."
        return float(a) / float(b)
