# Mission Lessons Assistant: an AI that shows the page it read

**Two space missions failed, and the reports that explain why are long and partly scanned. I built an app that answers questions from those reports only, and shows the page behind each answer.**

[Try the app](https://mission-les-sons-rag.streamlit.app/) · [See the code](https://github.com/abeljgeorge/Mission-Lessons-RAG)

![Start screen with a card for each mission and ready-made questions](screenshots/start-desktop.png)

- **What:** a question-answering app on Apollo 13 (1970) and Mars Climate Orbiter (1999)
- **When:** 22 to 27 December 2026
- **My part:** scope, product decisions, and review. I built it with Claude, an AI coding assistant.
- **Tools:** Gemini, ChromaDB, OpenCV, Streamlit, all free to use at this size

## The problem

Mars Climate Orbiter was lost after a mix-up between English and metric units. How did nobody catch it? The answer is in the investigation report, but few people will read it to find out.

A general chatbot will answer, but it may be repeating a well-known story, and it doesn't always show where the answer came from. The diagrams that explain a failure are harder still: you can't search a picture.

I built this for engineers, students and product managers who want the lesson without reading the whole report, and who need to be able to trust it.

## What it does

- **Answers from the reports only.** Each answer names the report and page, and opens a picture of that page.
- **Says so when the answer isn't there.** Then it offers questions that the reports can answer.
- **Recognises the reports' figures.** Take a photo of a diagram and ask about it.
- **Never leaves you with an empty box.** There are ready-made questions, follow-ups and a Surprise me button.

![An answer with numbered sources and follow-up questions](screenshots/answer-desktop.png)

## Three decisions that shaped it

**1. No source, no answer.** Code checks that each citation points to a passage the AI was given. An answer without a valid source is never shown. If nothing in the reports is close to the question, the AI isn't even asked.

**2. The AI doesn't decide what your photo shows.** My plan was to have Gemini describe the photo and search with that description. We built it and tested it on 37 pictures. It matched 4 of the 9 pictures that weren't in the app to a figure, with made-up reasons. So we replaced it with software that compares small details, such as corners and line ends. That got all 37 right, and your photo isn't sent to the AI.

![A photo of a figure next to the figure it matched, with the answer below](screenshots/photo-desktop.png)

**3. A person checks what the AI wrote about each figure.** Gemini described the 28 figure images once. Several descriptions were wrong: one said that a bare metal tank was wrapped in foil. Claude compared each one with its picture and corrected it, and I approved all 28 before the app could use them.

## The mistake that taught me most

Asked which astronaut's mistake caused the Apollo 13 explosion, an early version rightly said that the report blames no astronaut. Then it said the accident started in a sensor in the oxygen tank.

The report rules that out: the sensor "did not initiate the accident sequence". But the report had been cut into short pieces for searching, and the AI got one that began in the middle of that sentence.

The fix wasn't a better AI. We kept the short pieces for searching, and gave the AI the text around each one to read. It then gave the right cause in 5 of 5 tries. Two other failing questions had the same problem.

**What I learned:** when an AI gets something wrong, look first at what it was given to read.

## Results

The pass marks were set before building.

| Measure | Pass mark | First run | Final run |
| --- | --- | --- | --- |
| Typed questions answered correctly | 27 of 30 | 24 | **30** |
| Invented facts | 0 | 1 | **0** |
| Pictures handled correctly | 18 of 20 | 20 | **20** |
| Right page cited | 9 in 10 | 20 of 22 | **39 of 39** |

The AI model was the same in both runs. The stronger one I had planned to use was overloaded for days, so the app runs on a smaller, faster one. The gains came from what it was given to read, the instructions, and a short reasoning step.

## What these numbers don't show

- **They're probably better than real life.** We used the same questions to find and fix problems.
- **An AI did the grading.** Claude compared each answer with the expected one and checked doubtful claims in the reports.
- **Most test pictures were made by code**, as tilted, cropped or blurred copies of pages. Eight were real phone photos of a screen, and they all worked too.
- **It hasn't been tested with users yet.** I don't know which questions people will really ask.
- **It covers only part of the Apollo 13 report:** chapters 4 and 5, and two photos.
- **Free means limited.** All visitors share about 15 answers a minute. When it's busy, the app says so and offers to try again.

## What's next

Questions that the app can't answer are saved without names. They'll show what people want to know, and which mission to add next.

**More detail:** [all 50 tests and every miss](eval-results.md) · [every decision and its reason](DECISIONS.md)

*Includes NASA source material. NASA hasn't reviewed or endorsed this app.*
