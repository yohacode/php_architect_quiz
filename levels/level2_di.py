LEVEL_DATA = {
    "name": "Dependency Injection",
    "questions": [
        {
            "type": "mcq",
            "question": "Which injection type is preferred?",
            "choices": ["Property", "Constructor", "Global", "Static"],
            "answer": 2,
            "xp": 20,
        }
        ,
        {
            "type": "mcq",
            "question": "What is a common benefit of dependency injection?",
            "choices": ["Tighter coupling", "Easier testing", "Harder to mock", "More global state"],
            "answer": 2,
            "xp": 20,
        },
        {
            "type": "mcq",
            "question": "Which pattern describes providing dependencies from the outside rather than creating them internally?",
            "choices": ["Singleton", "Factory Method", "Dependency Injection", "Active Record"],
            "answer": 3,
            "xp": 20,
        },
        {
            "type": "mcq",
            "question": "Why is constructor injection often preferred over property injection?",
            "choices": [
                "It allows lazy loading always",
                "It ensures required dependencies are provided at construction",
                "It hides dependencies",
                "It prevents testing"
            ],
            "answer": 2,
            "xp": 25,
        }
    ],
}
