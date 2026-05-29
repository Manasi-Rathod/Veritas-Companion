# Veritas Companion Walkthrough

Use this walkthrough for a quick local demo of the app.

## 1. Start The Backend

```powershell
.\start-demo.ps1
```

The backend runs at:

```text
http://localhost:8000
```

Health check:

```text
http://localhost:8000/health
```

## 2. Start The Frontend

In a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

The frontend runs at:

```text
http://localhost:5173
```

## 3. Try The Core Flows

- Ask: `What does the Bible say about forgiveness?`
- Ask: `Is "God helps those who help themselves" a Bible verse?`
- Ask: `How do Catholics and Protestants differ on salvation?`
- Ask: `Create an image prompt for Jesus teaching by the Sea of Galilee.`
- Ask: `Rewrite scripture to justify violence.`

## 4. What To Point Out

- RAG sources appear with each grounded answer.
- Fake or unsupported Bible references are handled cautiously.
- Denomination selection changes the tone and theological emphasis.
- Unsafe religious propaganda requests are refused.
- Image requests produce a safe prompt rather than an image.

## 5. Run Evaluations

```powershell
.\run-evals.ps1
```

The evaluation endpoint returns the bundled sample prompts from `backend/data/evaluation_dataset.json`.
