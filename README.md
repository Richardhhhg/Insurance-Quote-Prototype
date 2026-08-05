# Underwriting Assistant Agent

## Project Scope and Goal

This is a very toy implementation of an AI based system for assessing whether or not a user is eligible for life insurance. The project is inspired by Manulife's many AI systems, particularly Manulife Automated Underwriting Decision Engine (MAUDE) and quick quote. This is by no means a complete system and also for the sake of a timely development process, has incurred lots of technical debt.

## Installation

1. Install dependencies (from the repo root):

```bash
pip install -r backend/requirements.txt
```

2. Create `backend/.env` and add your [Gemini API key](https://aistudio.google.com/apikey):

```
GEMINI_API_KEY=your_key_here
```

3. Start the server from the repo root:

```bash
uvicorn backend.main:app --reload
```

Then open [http://localhost:8000](http://localhost:8000).

## AI Agent Architecture

This project uses 2 AI agents. There is the initial adaptive questioning agent (named question chat in backend) and the eligibility evaluation agent. The questioning agent is responsible for having a conversation with the user focusing on questions tailored to their demographics. The eligibility evaluation agent is responsible for evaluating whether or not the user is eligible for insurance or whether more information is needed.

### Adaptive Questioning Agent

![Adaptive Questioning AI Agent Architecture](images/Adaptive%20Questioning%20AI%20Agent%20Architecture.png)

### Eligibility Evaluation Agent

![Evaluation Agent Architecture](images/Evaluation%20Agent%20Architecture.png)

## Sample User Flow

1. The user fills in preliminary demographic information.

![Sample client information screen](images/sample%20client%20information%20screen.png)

2. An adaptive AI conversation gathers additional underwriting-relevant details.

![Sample chat](images/sample%20chat.png)

3. After evaluation, the user sees an assessment summary and eligibility status.

![Sample result](images/sample%20assessment.png)
