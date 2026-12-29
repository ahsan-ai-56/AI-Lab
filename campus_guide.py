# Student Campus Guide
# Credit: written with help from Claude (AI)

graph = {
    "Helpdesk": ["IT", "Accounts", "Library"],
    "IT": ["Password Reset", "WiFi"],
    "Accounts": ["Fee Payment"],
    "Library": [],
    "Password Reset": [],
    "Fee Payment": [],
    "WiFi": []
}

rules = {
    "Password Reset": ["password", "login", "forgot"],
    "Fee Payment": ["fee", "fees", "challan", "pay", "payment"],
    "Library": ["book", "books", "library"],
    "WiFi": ["wifi", "internet", "network"]
}

replies = {
    "Password Reset": "Go to the Sir Zeshan office with your student card.",
    "Fee Payment": "Get your challan from the Accounts office.",
    "Library": "Please visit the library desk.",
    "WiFi": "Please report the WiFi problem to the IT office."
}


def tokenize(query):
    query = query.lower()
    for mark in ".,?!":
        query = query.replace(mark, "")
    return query.split()


def classify(words):
    for service in rules:
        for word in words:
            if word in rules[service]:
                return service
    return None


def bfs(start, goal):
    queue = [[start]]
    visited = [start]
    while queue:
        path = queue.pop(0)
        node = path[-1]
        if node == goal:
            return path
        for child in graph[node]:
            if child not in visited:
                visited.append(child)
                queue.append(path + [child])


while True:
    query = input("Enter your query (exit to quit): ")
    if query.lower() == "exit":
        break

    service = classify(tokenize(query))

    if service is None:
        print("Sorry, I did not understand. Please visit the Helpdesk.")
    else:
        print("Service:", service)
        print("Route:", " -> ".join(bfs("Helpdesk", service)))
        print("Reply:", replies[service])
