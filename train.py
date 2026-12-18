
import os
import csv
import matplotlib.pyplot as plt

from environment import ZombieSurvivalEnv
from agent import QLearningAgent


EPISODES = 3000

os.makedirs("results", exist_ok=True)

agent = QLearningAgent()

rewards_history = []
survival_history = []
supplies_history = []

print("\n===================================")
print(" ZOMBIE SURVIVAL - Q LEARNING")
print("===================================")

for episode in range(1, EPISODES + 1):

    # Train on medium difficulty
    env = ZombieSurvivalEnv("medium")
    state = env.reset()

    total_reward = 0
    done = False

    while not done:

        action = agent.choose_action(state, training=True)

        next_state, reward, done = env.step(action)

        agent.learn(
            state,
            action,
            reward,
            next_state,
            done
        )

        state = next_state
        total_reward += reward

    agent.decay_epsilon()

    rewards_history.append(total_reward)
    survival_history.append(env.steps)
    supplies_history.append(env.supplies_collected)

    if episode % 100 == 0:

        avg_reward = sum(rewards_history[-100:]) / 100
        avg_survival = sum(survival_history[-100:]) / 100
        avg_supplies = sum(supplies_history[-100:]) / 100

        print(
            f"Episode {episode}/{EPISODES} | "
            f"Reward: {avg_reward:.2f} | "
            f"Survival: {avg_survival:.1f} | "
            f"Supplies: {avg_supplies:.1f} | "
            f"Epsilon: {agent.epsilon:.3f}"
        )


# Save trained Q-table
agent.save("results/q_table.pkl")


# Save training results
with open(
    "results/training_history.csv",
    "w",
    newline=""
) as file:

    writer = csv.writer(file)

    writer.writerow([
        "Episode",
        "Reward",
        "Survival_Steps",
        "Supplies_Collected"
    ])

    for i in range(EPISODES):

        writer.writerow([
            i + 1,
            rewards_history[i],
            survival_history[i],
            supplies_history[i]
        ])


# Reward visualization
plt.figure(figsize=(10, 5))
plt.plot(rewards_history)
plt.title("Q-Learning Training Rewards")
plt.xlabel("Episode")
plt.ylabel("Reward")
plt.grid()
plt.savefig("results/training_rewards.png")
plt.close()


# Survival visualization
plt.figure(figsize=(10, 5))
plt.plot(survival_history)
plt.title("Survival Performance")
plt.xlabel("Episode")
plt.ylabel("Survival Steps")
plt.grid()
plt.savefig("results/survival_performance.png")
plt.close()


# Supplies visualization
plt.figure(figsize=(10, 5))
plt.plot(supplies_history)
plt.title("Supplies Collected During Training")
plt.xlabel("Episode")
plt.ylabel("Supplies Collected")
plt.grid()
plt.savefig("results/supplies_collected.png")
plt.close()


print("\n===================================")
print(" TRAINING COMPLETED")
print("===================================")
print("Episodes:", EPISODES)
print("Final average reward:",
      round(sum(rewards_history[-100:]) / 100, 2))
print("Final average survival:",
      round(sum(survival_history[-100:]) / 100, 2))
print("Q-table states:", len(agent.q_table))
print("Results saved in results folder.")
