class ConversationMemory:
    def __init__(self, max_turns=10):
        self.history = []
        self.max_turns = max_turns

    def add_turn(self, role, content):
        """
        role: 'user' or 'agent'
        content: string
        """
        self.history.append({"role": role, "content": content})
        if len(self.history) > self.max_turns:
            self.history.pop(0)

    def get_context_string(self):
        return "\n".join([f"{t['role']}: {t['content']}" for t in self.history])

    def get_last_entity(self):
        # Scan history backwards for a potential symbol?
        # This implies we store metadata or parse history.
        # For this MVP, we might rely on the Processor to store the 'current_context_entity' explicitly, 
        # or we scan messages.
        pass
