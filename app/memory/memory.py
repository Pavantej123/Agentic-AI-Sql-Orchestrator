from collections import defaultdict

# In-memory storage (can later replace with Redis)
user_memory = defaultdict(list)


def get_history(user_id: str):
    return user_memory[user_id]


def add_to_memory(user_id: str, query: str, response: str):
    user_memory[user_id].append({
        "query": query,
        "response": response
    })