# 🍳 Recipe Management System

A desktop application built using Python and CustomTkinter that allows users to manage ingredients, create recipes, and cook recipe with auto inventory balanced.

This project focuses on combining GUI development with database management using MySQL.

---

## 🚀 Features

### 🥕 Ingredient Management
- Add, update, delete ingredients
- View ingredient list
- Select and manage items interactively

### 📖 Recipe Management
- Create recipes with multiple ingredients
- Update and delete recipes
- View all saved recipes
- Associate ingredients with recipes

### 🍲 Cooking System
- Start cooking a selected recipe
- Timer/clock integration

### 🎛️ UI Features
- Multi-frame navigation
- Interactive listboxes and treeviews
- Dynamic UI updates
- Basic animations (sliding, transitions)

---

## 🛠️ Tech Stack

- Python
- CustomTkinter (GUI)
- MySQL (database)
- Tkinter event-driven architecture

---

## 🧠 Key Implementation Details

- **Database Integration:** All ingredients and recipes are stored and managed using MySQL
- **State Management:** UI updates dynamically based on user actions (selection, editing, cooking)
- **Event Handling:** Functions like `on_select`, `start_cooking`, and `update_clock` drive interactivity
- **Modular Logic:** Separate functions handle CRUD operations and UI rendering

---

## ▶️ How to Run

### Prerequisites
- Python installed
- MySQL server running

### Setup

1. Clone the repository:
```bash
git clone <YOUR_GIT_URL>
cd <PROJECT_NAME>
