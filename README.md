# 🚁 NeurAero — Cognitive Agentic AI for Autonomous Flight Systems

An LLM-powered autonomous flight system featuring cognitive decision-making,
a real-time 3D Three.js dashboard, and physics-based obstacle avoidance.

## 🎥 Demo

https://github.com/pawanmoun18/NeurAero/assets/demo.mp4

## ✨ Features

- 🧠 Multi-agent AI system using Master–Worker architecture
- 🎮 Real-time 3D flight dashboard built with Three.js
- 🔁 Reinforcement Learning (PPO, SAC) for adaptive flight control
- 🚧 Physics-based obstacle detection and avoidance
- ⚡ Real-time inference on edge devices for low-latency operations
- 🤖 Cognitive decision-making using LLM reasoning

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core AI/ML logic |
| Reinforcement Learning (PPO, SAC) | Adaptive flight control |
| Three.js | Real-time 3D visualization dashboard |
| LLM / AI Agents | Cognitive decision-making |
| Edge AI | Real-time onboard inference |

## 🏗️ Architecture
```
┌─────────────────────────────────────┐
│           Master Agent              │
│   (High-level decision making)      │
└────────────┬────────────────────────┘
             │
    ┌────────┴─────────┐
    │                  │
┌───▼────┐        ┌────▼───┐
│ Worker │        │ Worker │
│ Agent 1│        │ Agent 2│
│(Flight)│        │(Avoid) │
└────────┘        └────────┘
```

## 🚀 Getting Started
```bash
git clone https://github.com/pawanmoun18/NeurAero.git
cd NeurAero
pip install -r requirements.txt
python main.py
```

## 📂 Project Structure
```
NeurAero/
├── src/
│   ├── agents/        # Master & Worker agent logic
│   ├── rl/            # PPO & SAC implementations
│   └── inference/     # Edge device inference engine
├── dashboard/         # Three.js real-time 3D dashboard
├── requirements.txt
└── README.md
```

## 🤝 Contributors

- [Pawan Kumar](https://github.com/pawanmoun18)

## 📄 License

MIT License — feel free to use and modify.
