
import pickle
import os
import random


class QLearningAgent:

    def __init__(
        self,
        learning_rate=0.1,
        discount_factor=0.95,
        epsilon=1.0,
        epsilon_decay=0.995,
        min_epsilon=0.05
    ):
        self.q_table = {}

        self.lr = learning_rate
        self.gamma = discount_factor
        self.epsilon = epsilon
        self.epsilon_decay = epsilon_decay
        self.min_epsilon = min_epsilon

        self.actions = [0, 1, 2, 3, 4]

    def get_q_values(self, state):
        if state not in self.q_table:
            self.q_table[state] = [0.0] * len(self.actions)

        return self.q_table[state]

    def choose_action(self, state, training=True):

        if training and random.random() < self.epsilon:
            return random.choice(self.actions)

        q_values = self.get_q_values(state)
        max_value = max(q_values)

        best_actions = [
            action
            for action, value in enumerate(q_values)
            if value == max_value
        ]

        return random.choice(best_actions)

    def learn(self, state, action, reward, next_state, done):

        current_q = self.get_q_values(state)[action]

        if done:
            target = reward
        else:
            next_max = max(self.get_q_values(next_state))
            target = reward + self.gamma * next_max

        updated_q = current_q + self.lr * (target - current_q)

        self.q_table[state][action] = updated_q

    def decay_epsilon(self):

        self.epsilon = max(
            self.min_epsilon,
            self.epsilon * self.epsilon_decay
        )

    def save(self, path="results/q_table.pkl"):

        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

        data = {
            "q_table": self.q_table,
            "epsilon": self.epsilon
        }

        with open(path, "wb") as file:
            pickle.dump(data, file)

        print("Q-table saved successfully!")

    def load(self, path="results/q_table.pkl"):

        if not os.path.exists(path):
            raise FileNotFoundError(
                f"Trained Q-table not found: {path}"
            )

        with open(path, "rb") as file:
            data = pickle.load(file)

        self.q_table = data["q_table"]
        self.epsilon = data.get("epsilon", self.min_epsilon)

        print("Q-table loaded successfully!")
