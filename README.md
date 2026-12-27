# ReturnWise AI – Intelligent E-commerce Return & Complaint Management System

ReturnWise AI is an AI-powered e-commerce return and complaint management application that combines a user-friendly dashboard with an intelligent conversational chatbot.
The application helps customers access order-related information, check return and refund details, and resolve complaints through a natural language-based chatbot.

Unlike traditional systems that depend mainly on predefined complaint categories, ReturnWise AI allows customers to describe their issues in their own words. 
The chatbot uses machine learning-based intent classification and guided follow-up questions to understand customer requirements and direct them towards the appropriate workflow.

## Problem Statement

Traditional e-commerce return systems often require customers to navigate predefined categories and options to report an issue. 
Customers may not always know which category accurately represents their problem.
This can make complaint registration and return assistance confusing.

## Proposed Solution

ReturnWise AI combines dashboard-based functionality with conversational AI assistance.

- The **Dashboard** provides access to available application features and order-related information.
- The **AI Chatbot** allows customers to describe complaints naturally, identifies their probable intent, asks relevant follow-up questions, and guides them through appropriate workflows.

## Key Features

### Dashboard and Application Features

- User-friendly dashboard for accessing application functionality.
- Access to available order-related information.
- Order and product detail retrieval.
- Return-related information and eligibility checking.
- Refund information and status checking.

### AI Chatbot Features

- **Natural Language Interaction:** Customers can describe their issues without selecting predefined categories.
- **Intent Classification:** Uses TF-IDF and Logistic Regression to identify probable complaint intents.
- **Guided Clarification:** Asks relevant follow-up questions when the complaint is unclear or incomplete.
- **Context-Aware Conversations:** Uses conversation history to interpret customer responses.
- **Order Lookup:** Retrieves customer orders using registered email information.
- **Return Assistance:** Guides customers through return eligibility and return-request workflows.
- **Refund Assistance:** Helps customers check existing refund information.
- **AI-Powered Assistance:** Uses Google Gemini API for supported conversational tasks.

## How the System Works

1. Customers access the application through the dashboard.
2. They can explore available order, return, and refund-related features.
3. For complaint assistance, customers interact with the AI chatbot.
4. The chatbot receives the complaint through the FastAPI backend.
5. The ML model predicts the probable complaint intent.
6. If more information is needed, the chatbot asks context-specific follow-up questions.
7. Conversation history helps the chatbot understand the customer's responses.
8. The backend retrieves relevant information from MySQL.
9. The chatbot guides the customer through the appropriate workflow.

## Machine Learning Approach

The chatbot uses a text classification pipeline:

**TF-IDF Vectorization:** Converts customer messages into numerical features.

**Logistic Regression:** Predicts the probable complaint intent.

**Intent Clarification:** Uses guided questions to collect missing information.

**Context-Based Understanding:** Uses conversation history and additional customer responses to improve intent understanding.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React.js, Vite |
| Backend | Python, FastAPI |
| Database | MySQL |
| Machine Learning | Scikit-learn |
| Text Vectorization | TF-IDF |
| Classification | Logistic Regression |
| Generative AI | Google Gemini API |

## Application Screenshots

The `screenshots/` folder contains images of the application's dashboard, chatbot interface, and various features.

## Backend API

| Endpoint | Method | Description |
|---|---|---|
| `/` | GET | Backend health check |
| `/predict` | POST | Complaint intent prediction |
| `/orders/{order_id}` | GET | Retrieve order details |
| `/chat` | POST | Process chatbot conversations |

API documentation:

`http://127.0.0.1:8000/docs`

## Installation and Setup

### Prerequisites

- Python 3.10+
- Node.js and npm
- MySQL Server
- Git

### Clone Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd ReturnwiseAI
```

### Backend Setup

```bash
python -m venv venv
```

Activate the virtual environment on Windows:

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure the MySQL connection and Gemini API key using your local environment configuration.

### Database Setup

1. Start MySQL Server.
2. Create the required database.
3. Create or import the required tables.
4. Configure the database credentials.

### Start Backend

Run this command from the directory containing `main.py`:

```bash
cd backend
python -m uvicorn main:app --reload
```

### Start Frontend

```bash
cd frontend
npm install
npm run dev
```

Open the frontend URL displayed in your terminal.

## Future Enhancements

- Integration with real e-commerce platforms.
- Improved multilingual complaint understanding.
- Expansion of the intent classification dataset.
- Enhanced chatbot evaluation.
- Further automation of return and refund workflows.

## Project Information

**Project:** ReturnWise AI

**Project Type:** Individual Project

**Category:** AI / Machine Learning / Full-Stack Development

**Objective:** To simplify e-commerce complaint handling and return management through dashboard-based functionality and natural language interaction.

---

Developed as an individual project.
