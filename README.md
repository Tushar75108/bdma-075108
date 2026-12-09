# Big Data Management and Analytics (BDMA)

**Tushar Raj Sharma | Roll No. 075108 | Section L**

Individual assignment portfolio — MongoDB data management, analytical aggregation and managerial decision support.

## Project portfolio

| Assignment | Business domain | Deliverables |
|---|---|---|
| [01 — Aarogya Health Insurance](assignment1/README.md) | Health insurance claims management | Four collections, 553 raw / 550 cleaned documents, 18 controlled anomalies, ten business analyses |
| [02 — QuickMart](assignment2/README.md) | Quick-commerce operations and profitability | Five collections, 3,292 documents, two business problems, financial reconciliation |

Both projects use fictional, reproducible synthetic data. They do not describe actual company performance.

## Key findings

| Aarogya Health Insurance | QuickMart |
|---|---|
| 60% of 300 claims settled | 92% order fulfilment |
| INR 22.85 lakh pending submitted claims | 40.43% late delivery rate |
| 11.46 days average settlement duration | INR 20.10 lakh net revenue; 21.53% contribution margin |

## Repository navigation

```text
bdma-075108/
├── README.md
├── .gitignore
├── assignment1/
│   ├── README.md
│   ├── raw_data/ and cleaned_data/
│   ├── queries/ and query_results/
│   └── screenshots/ and supporting documentation
└── assignment2/
    ├── README.md
    ├── raw_data/ and cleaned_data/
    ├── queries/ and query_results/
    └── screenshots/ and supporting documentation
```

Each assignment README provides the business context, data architecture, reproduction instructions, results, limitations and evidence links.

**Technology:** MongoDB Atlas, MongoDB Compass, mongosh, Python, Extended JSON and GitHub.

**Academic transparency:** ChatGPT assisted with synthetic data generation, query drafting, verification and documentation. Database execution and exports were performed by the student. Independent Python results are distinguished from MongoDB console evidence. No real customer or patient data is intended to be included.
