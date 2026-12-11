# PrepMate Demonstration Script

Target duration: 3–5 minutes. Use a fresh non-sensitive profile ID for the live demonstration.

## Introduction (30 Seconds)

Hello everyone.

Today I will demonstrate PrepMate, a conversational placement preparation resource finder. PrepMate helps students discover relevant learning resources based on their career goals, skills, preparation timeline, and previous interactions.

---

## Scenario 1: Resource Request

Profile ID:

yaswanthi_demo

User Input:

I am preparing for a Data Scientist role. I prefer Python and Machine Learning. I have 3 months.

Demonstration Points:

- Enter the Profile ID.
- Submit the query.
- Show the returned recommendations.
- Explain the displayed resource title, category, level, description, and resource link.

Expected Result:

Relevant resources from the curated catalogue are displayed. In the observed local run, Python and Machine Learning resources were returned.

---

## Scenario 2: Contextual Follow-Up

User Input:

Recommend Machine Learning resources.

Demonstration Points:

- Submit the follow-up query without repeating the previous details.
- Inspect whether the saved Data Scientist role, preferred skills and three-month timeline remain available.

Expected Result:

Machine Learning resources are displayed alongside the saved profile. This was observed locally; daily study-hour handling has not been verified.

---

## Scenario 3: Request More Resources

User Input:

Show me more.

Demonstration Points:

- Submit the request.
- Compare returned resource titles with earlier recommendations to check duplicate exclusion and topic retention.

Expected Result:

Intended behaviour: additional relevant resources without duplication.

Observed limitation: the local run returned some previously displayed Python resources and shifted from Machine Learning to general Data Scientist preparation. Report this as a backend review item, not a successful duplicate-exclusion test.

---

## Scenario 4: Unsupported Topic

User Input:

Recommend resources for cooking.

Demonstration Points:

- Submit the query.
- Observe the system response.

Expected Result:

Expected behaviour: the application indicates that the requested topic is not available in the resource catalog. This exact cooking query has not yet been verified; report the actual response during the demonstration.

---

## Scenario 5: Saved Profile Inspection

Demonstration Points:

- Open the "Inspect saved profile (L5 memory)" section.
- Explain how saved profile information is stored and retrieved.

Expected Result:

Stored profile preferences are displayed. The role, preferred skills and three-month timeline were visible in the local test.

---

## About the Prototype

Open the "About this prototype" section and explain:

- SQLite is used for persistent profile storage.
- FAISS is used for semantic retrieval.
- Sentence Transformers are used to generate embeddings.
- The current implementation uses deterministic application logic.
- No generative LLM is used in this version.

---

## Conclusion

PrepMate combines conversational interaction, semantic search and persistent profile memory to recommend placement-preparation resources. The interface and basic recommendations were verified locally. Context handling and duplicate exclusion need further review. Automated test results are not claimed here.

Thank you.