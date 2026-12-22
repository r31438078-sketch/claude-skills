# Content model

TypeScript shapes for the content files. Build zod schemas from them, and
validate every content file in CI. Keep content in the repo as JSON or MDX so
every change is reviewed and versioned.

```ts
type ReviewStatus = "draft" | "in-review" | "reviewed" | "published" | "retired";

interface Source {
  id: string;                 // "aha-acls-2025"
  kind: "guideline" | "systematic-review" | "trial" | "review" | "textbook" | "other";
  title: string;
  issuer?: string;            // guideline body or journal
  year: number;
  version?: string;           // guideline version or textbook edition
  region?: string;            // where the guideline applies
  pmid?: string;
  doi?: string;
  url?: string;
  checked: string;            // ISO date someone confirmed it resolves and says this
}

interface Claim {             // one checkable statement
  text: string;
  sourceIds: string[];        // at least one; [] means "needs source" and blocks publishing
  page?: string;              // page, section, table or figure in the source
}

interface Review {
  status: ReviewStatus;
  reviewer?: string;          // clinician name and role
  reviewedOn?: string;        // ISO date
  notes?: string;
}

interface Topic {
  id: string;
  title: string;
  objectives: { id: string; bloom: "remember" | "understand" | "apply" | "analyse" | "evaluate"; text: string }[];
  blueprint?: string[];       // exam blueprint or curriculum codes
  sections: { heading: string; body: string; claims: Claim[]; mediaIds?: string[] }[];
  review: Review;
}

interface Question {          // single best answer, NBME style
  id: string;
  objectiveIds: string[];
  stem: string;               // vignette and lead-in question, no answer cues
  options: { text: string; isCorrect: boolean; explanation: string }[]; // 5 options, 1 correct
  sourceIds: string[];
  tags: { system?: string; discipline?: string; difficulty?: 1 | 2 | 3 | 4 | 5 };
  review: Review;
}

interface Flashcard {
  id: string;
  objectiveIds: string[];
  type: "basic" | "cloze" | "image-occlusion";
  front: string;
  back: string;
  mediaId?: string;
  sourceIds: string[];
  review: Review;
}

interface AlgorithmNode {     // clinical algorithm as data
  id: string;
  kind: "start" | "question" | "action" | "end";
  text: string;               // the step or the decision, copied from the source
  options?: { label: string; next: string }[]; // question nodes
  next?: string;              // action nodes
  sourceIds: string[];
}

interface Algorithm {
  id: string;
  title: string;
  sourceIds: string[];        // the published algorithm, with version
  start: string;
  nodes: AlgorithmNode[];     // tests walk every path from start to each end
  review: Review;
}

interface Media {
  id: string;
  kind: "illustration" | "diagram" | "photo" | "radiology" | "video" | "audio";
  file: string;
  alt: string;                // what a learner must notice, not "image of..."
  origin: "biorender" | "servier" | "nih-bioart" | "own" | "other";
  sourceUrl?: string;
  licence: string;            // "CC BY 4.0", "public domain", "BioRender plan licence"
  credit?: string;            // exact credit text to display
  changes?: string;           // what was modified
  review: Review;
}
```

Spaced repetition: store one FSRS card state per learner and flashcard
(ts-fsrs `Card`), and the review log, locally first.
