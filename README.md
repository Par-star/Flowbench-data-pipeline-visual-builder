# 🚀 FlowBench – Visual Data Pipeline Builder

> A modern full-stack visual ETL platform that enables users to build, execute, and monitor data pipelines through an intuitive drag-and-drop interface.

Inspired by **n8n**, **Apache Airflow**, and **Node-RED**, FlowBench combines a visual workflow builder with a real backend execution engine capable of processing data from multiple sources.

---

## 🌐 Live Demo

### 🚀 Frontend
**https://data-pipeline-visual-builder.netlify.app/**

### 📚 Backend API (Swagger)
**http://localhost:8000/docs**

---

![Next.js](https://img.shields.io/badge/Next.js-15-black?logo=nextdotjs)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791?logo=postgresql)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript)
![TailwindCSS](https://img.shields.io/badge/TailwindCSS-4-38B2AC?logo=tailwindcss)
![MIT License](https://img.shields.io/badge/License-MIT-green)

---

# 📖 Overview

FlowBench is a full-stack visual ETL and workflow automation platform that allows users to create, execute, and monitor data pipelines without writing complex backend scripts.

Using an interactive drag-and-drop interface, users can build workflows that extract, transform, and load (ETL) data from multiple sources such as CSV files, REST APIs, and SQL databases.

Unlike static workflow demos, every pipeline is executed through a real backend execution engine that performs actual data processing and returns live execution results.

---

# ✨ Features

## 🎨 Visual Workflow Builder

- Drag & Drop pipeline editor
- Interactive node-based workflow creation
- Connect and disconnect nodes visually
- Edit node configurations
- Save and reopen workflows
- Responsive UI
- Dark mode interface

---

## ⚙️ Real Backend Execution

Every workflow is executed by the backend.

### 📥 Extract

Supports data collection from:

- CSV Files
- Remote CSV URLs
- REST APIs
- PostgreSQL Databases
- Demo Data Generator

---

### 🔄 Transform

Perform common ETL operations:

- Filter Rows
- Rename Columns
- Map Fields
- Aggregate Data
- Join Multiple Datasets
- Chain Transformations

---

### 📤 Load

Export processed data to:

- PostgreSQL
- CSV Files
- Webhooks (HTTP POST)

---

# 📊 Live Execution

When the user clicks **Run Pipeline**, FlowBench:

- Validates the workflow
- Executes every node
- Transfers data between nodes
- Returns execution results
- Displays processed row counts
- Shows detailed execution logs
- Stores execution history

---

# 💾 Database Support

FlowBench stores:

- Users
- Projects
- Pipelines
- Workflow Nodes
- Node Connections
- Execution Logs
- Run History

Everything is persisted inside PostgreSQL.

---

# 🔌 REST API

The backend exposes a complete REST API.

Available endpoints include:

- Create Pipeline
- Update Pipeline
- Delete Pipeline
- Execute Pipeline
- List Pipelines
- Execution History
- Logs

Interactive API documentation is available via Swagger.

```
http://localhost:8000/docs
```

---

# 🏗 Architecture

```text
                Next.js Frontend
                       │
                       ▼
          React Flow Visual Builder
                       │
                       ▼
              FastAPI Backend
                       │
                       ▼
         Pipeline Execution Engine
                       │
                       ▼
     Extract → Transform → Load (ETL)
                       │
      ┌────────────────┴──────────────┐
      ▼                               ▼
 PostgreSQL                   CSV / Webhooks
                       │
                       ▼
              Execution Logs & History
```

---

# 🛠 Tech Stack

## Frontend

- Next.js 15
- React
- TypeScript
- Tailwind CSS
- React Flow
- Zustand
- Framer Motion
- React Query
- shadcn/ui

## Backend

- FastAPI
- SQLAlchemy
- Pandas
- Pydantic
- Uvicorn

## Database

- PostgreSQL

## DevOps

- Docker
- Docker Compose

---

# 📂 Project Structure

```
flowbench/

├── frontend/
│
│   ├── app/
│   ├── components/
│   ├── hooks/
│   ├── store/
│   ├── lib/
│   ├── public/
│   └── styles/
│
├── backend/
│
│   ├── app/
│   ├── executor/
│   ├── models/
│   ├── routers/
│   ├── services/
│   ├── schemas/
│   └── database.py
│
├── docker-compose.yml
├── README.md
└── .env.example
```

---

# 🚀 Getting Started

## Clone Repository

```bash
git clone https://github.com/yourusername/flowbench.git

cd flowbench
```

---

## Frontend

```bash
cd frontend

npm install

npm run dev
```

Frontend will be available at

```
http://localhost:3000
```

---

## Backend

```bash
cd backend

pip install -r requirements.txt

uvicorn app.main:app --reload
```

Backend runs at

```
http://localhost:8000
```

---

## Configure Database

Create a PostgreSQL database and update your `.env` file.

```env
DATABASE_URL=postgresql://username:password@localhost:5432/flowbench
```

Run migrations.

```bash
alembic upgrade head
```

---

# 📈 Current Capabilities

- ✅ Visual Drag & Drop Builder
- ✅ Interactive React Flow Canvas
- ✅ CSV Import
- ✅ REST API Integration
- ✅ Database Queries
- ✅ Filter Rows
- ✅ Aggregate Data
- ✅ Join Data
- ✅ Export CSV
- ✅ Export Database
- ✅ Webhook Support
- ✅ PostgreSQL Storage
- ✅ Pipeline Persistence
- ✅ Execution Logs
- ✅ Execution History
- ✅ Swagger Documentation

---

# 🖼 Screenshots

## Landing Page

_Add screenshot here_

---

## Dashboard

_Add screenshot here_

---

## Pipeline Builder

_Add screenshot here_

---

## Execution Logs

_Add screenshot here_

---

# 🔮 Roadmap

- Authentication (JWT)
- OAuth Login
- Google Sheets Integration
- Gmail Integration
- Slack Integration
- Notion Integration
- Scheduling (Cron Jobs)
- Conditional Nodes
- Parallel Execution
- Retry Mechanism
- AI Pipeline Generator
- AI Assistant
- Team Workspaces
- Role-Based Access Control
- Cloud Deployment
- Marketplace for Custom Nodes

---

# 🎯 Inspiration

FlowBench is inspired by industry-leading workflow automation platforms including:

- n8n
- Apache Airflow
- Node-RED
- KNIME
- Microsoft Power Automate

While FlowBench currently focuses on visual ETL pipelines and backend execution, it is designed with extensibility in mind for future integrations and enterprise workflow automation.

---

# 🤝 Contributing

Contributions are welcome!

1. Fork this repository

2. Create a new feature branch

```bash
git checkout -b feature/amazing-feature
```

3. Commit your changes

```bash
git commit -m "Add amazing feature"
```

4. Push the branch

```bash
git push origin feature/amazing-feature
```

5. Open a Pull Request

---

# 📄 License

This project is licensed under the MIT License.

---

# ⭐ Show Your Support

If you found this project useful, please consider giving it a **⭐ Star** on GitHub.

It helps the project reach more developers and encourages future improvements.

---

## 👨‍💻 Author

**Parika Chaudhary**

AI & Data Science Undergraduate | Full-Stack Developer | Machine Learning Enthusiast

GitHub: https://github.com/yourusername

LinkedIn: https://linkedin.com/in/yourprofile
