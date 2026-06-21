import fs from "node:fs/promises";
import path from "node:path";
import { Presentation, PresentationFile } from "@oai/artifact-tool";

const projectRoot = process.env.PROJECT_ROOT || process.cwd();
const outputDir = path.join(projectRoot, "outputs");
const previewDir = path.join(outputDir, "presentation_preview");
const deckPath = path.join(outputDir, "local_pdf_chatbot_final_presentation.pptx");

const slideSize = { width: 1280, height: 720 };
const page = { left: 72, top: 56, width: 1136, height: 608 };

const palette = {
  bg: "#F8FAFC",
  panel: "#FFFFFF",
  navy: "#0F172A",
  slate: "#475569",
  teal: "#0F766E",
  gold: "#C2410C",
  softBlue: "#E2E8F0",
  softTeal: "#D1FAE5",
  softAmber: "#FEF3C7",
  border: "#CBD5E1",
};

async function writeBlob(filePath, blob) {
  await fs.writeFile(filePath, new Uint8Array(await blob.arrayBuffer()));
}

function addText(slide, text, position, style = {}) {
  const shape = slide.shapes.add({
    geometry: "textbox",
    position,
    fill: "none",
    line: { style: "solid", fill: "none", width: 0 },
  });
  shape.text = text;
  shape.text.style = style;
  return shape;
}

function addPanel(slide, position, fill = palette.panel, border = palette.border) {
  return slide.shapes.add({
    geometry: "roundRect",
    position,
    fill,
    line: { style: "solid", fill: border, width: 1 },
    borderRadius: "rounded-2xl",
    shadow: "shadow-sm",
  });
}

function addTopRule(slide, label, slideNum) {
  addText(
    slide,
    label.toUpperCase(),
    { left: page.left, top: 18, width: 280, height: 20 },
    { fontSize: 12, bold: true, color: palette.teal },
  );
  addText(
    slide,
    `Slide ${slideNum}`,
    { left: 1110, top: 18, width: 100, height: 20 },
    { fontSize: 12, color: palette.slate, alignment: "right" },
  );
}

function addTitleBlock(slide, title, subtitle, slideNum, label = "Local PDF Chatbot") {
  slide.background.fill = palette.bg;
  addTopRule(slide, label, slideNum);
  addText(
    slide,
    title,
    { left: page.left, top: page.top, width: 780, height: 110 },
    { fontSize: 36, bold: true, color: palette.navy, alignment: "left" },
  );
  if (subtitle) {
    addText(
      slide,
      subtitle,
      { left: page.left, top: page.top + 82, width: 860, height: 70 },
      { fontSize: 20, color: palette.slate, alignment: "left" },
    );
  }
}

function addBulletLines(slide, lines, left, top, width, fontSize = 22, color = palette.navy) {
  const lineHeight = fontSize + 14;
  lines.forEach((line, index) => {
    addText(
      slide,
      `• ${line}`,
      { left, top: top + index * lineHeight, width, height: lineHeight + 4 },
      { fontSize, color, alignment: "left" },
    );
  });
}

function addMetricCard(slide, title, value, note, position, fill) {
  addPanel(slide, position, fill);
  addText(
    slide,
    title.toUpperCase(),
    { left: position.left + 18, top: position.top + 16, width: position.width - 36, height: 20 },
    { fontSize: 12, bold: true, color: palette.slate },
  );
  addText(
    slide,
    value,
    { left: position.left + 18, top: position.top + 42, width: position.width - 36, height: 46 },
    { fontSize: 28, bold: true, color: palette.navy },
  );
  addText(
    slide,
    note,
    { left: position.left + 18, top: position.top + 90, width: position.width - 36, height: 52 },
    { fontSize: 16, color: palette.slate },
  );
}

function addStepCard(slide, number, title, text, position, fill) {
  addPanel(slide, position, fill);
  addText(
    slide,
    String(number).padStart(2, "0"),
    { left: position.left + 18, top: position.top + 14, width: 42, height: 26 },
    { fontSize: 22, bold: true, color: palette.gold },
  );
  addText(
    slide,
    title,
    { left: position.left + 18, top: position.top + 46, width: position.width - 36, height: 34 },
    { fontSize: 22, bold: true, color: palette.navy },
  );
  addText(
    slide,
    text,
    { left: position.left + 18, top: position.top + 88, width: position.width - 36, height: position.height - 98 },
    { fontSize: 17, color: palette.slate },
  );
}

async function main() {
  await fs.mkdir(outputDir, { recursive: true });
  await fs.mkdir(previewDir, { recursive: true });

  const presentation = Presentation.create({ slideSize });

  {
    const slide = presentation.slides.add();
    slide.background.fill = palette.bg;
    addTopRule(slide, "IITB Project 3", 1);
    addText(
      slide,
      "Local PDF Chatbot",
      { left: 84, top: 118, width: 650, height: 86 },
      { fontSize: 50, bold: true, color: palette.navy },
    );
    addText(
      slide,
      "A fully local RAG system for document question answering using Streamlit, ChromaDB, SentenceTransformers, and Ollama.",
      { left: 84, top: 216, width: 650, height: 110 },
      { fontSize: 24, color: palette.slate },
    );
    addPanel(slide, { left: 796, top: 118, width: 400, height: 404 }, palette.softTeal);
    addText(
      slide,
      "Core Idea",
      { left: 830, top: 156, width: 200, height: 28 },
      { fontSize: 18, bold: true, color: palette.teal },
    );
    addBulletLines(
      slide,
      [
        "Upload a PDF",
        "Extract and chunk text locally",
        "Generate embeddings offline",
        "Retrieve relevant chunks",
        "Answer from the document only",
      ],
      830,
      210,
      300,
      22,
      palette.navy,
    );
    addText(
      slide,
      "Submission artifacts: working app, technical report, and final presentation.",
      { left: 830, top: 468, width: 300, height: 82 },
      { fontSize: 16, color: palette.slate },
    );
  }

  {
    const slide = presentation.slides.add();
    addTitleBlock(
      slide,
      "Problem Statement And Project Objective",
      "Why a local document-grounded chatbot is useful and what this system is designed to achieve.",
      2,
    );
    addPanel(slide, { left: 72, top: 188, width: 532, height: 360 }, "#FFFFFF");
    addPanel(slide, { left: 676, top: 188, width: 532, height: 360 }, "#FFFFFF");
    addText(slide, "Problem", { left: 104, top: 214, width: 120, height: 30 }, { fontSize: 24, bold: true, color: palette.navy });
    addBulletLines(
      slide,
      [
        "Keyword search does not capture semantic meaning.",
        "Full-document prompting is inefficient and context-limited.",
        "Cloud APIs can increase cost and reduce privacy.",
        "Users need grounded answers, not hallucinated summaries.",
      ],
      104,
      264,
      430,
      20,
    );
    addText(slide, "Objective", { left: 708, top: 214, width: 140, height: 30 }, { fontSize: 24, bold: true, color: palette.navy });
    addBulletLines(
      slide,
      [
        "Accept a PDF through a simple web interface.",
        "Store semantic vectors in a local database.",
        "Use a local LLM to answer from retrieved evidence.",
        "Return a fallback when the answer is not in the PDF.",
      ],
      708,
      264,
      430,
      20,
    );
  }

  {
    const slide = presentation.slides.add();
    addTitleBlock(
      slide,
      "Why Retrieval-Augmented Generation Fits This Use Case",
      "RAG keeps the language model grounded in the uploaded document instead of relying on general background knowledge.",
      3,
    );
    addMetricCard(slide, "Grounding", "Document-first answers", "The model answers from retrieved PDF chunks rather than external memory.", { left: 72, top: 214, width: 250, height: 170 }, palette.softTeal);
    addMetricCard(slide, "Privacy", "Fully local stack", "Embeddings, vector storage, and generation stay on the user's machine.", { left: 350, top: 214, width: 250, height: 170 }, palette.softAmber);
    addMetricCard(slide, "Efficiency", "Targeted context only", "Only the most relevant chunks are sent to the LLM instead of the whole file.", { left: 628, top: 214, width: 250, height: 170 }, "#E0F2FE");
    addMetricCard(slide, "Reliability", "Fallback when unsupported", "If the answer is missing, the assistant says it is unavailable in the document.", { left: 906, top: 214, width: 250, height: 170 }, "#F1F5F9");
    addPanel(slide, { left: 72, top: 422, width: 1084, height: 118 }, "#FFFFFF");
    addText(
      slide,
      "In short: RAG lets us combine semantic retrieval with local generation so the chatbot is practical, privacy-friendly, and more trustworthy for PDF-based Q&A.",
      { left: 102, top: 454, width: 1024, height: 50 },
      { fontSize: 22, color: palette.navy, alignment: "center" },
    );
  }

  {
    const slide = presentation.slides.add();
    addTitleBlock(slide, "End-To-End Workflow", "The application follows a seven-step pipeline from upload to grounded answer generation.", 4);
    const topY = 206;
    const bottomY = 390;
    const width = 244;
    const height = 158;
    addStepCard(slide, 1, "Upload PDF", "User selects a 5-6 page document from the web interface.", { left: 72, top: topY, width, height }, "#FFFFFF");
    addStepCard(slide, 2, "Extract Text", "PyMuPDF reads page-wise text from the uploaded file.", { left: 356, top: topY, width, height }, "#FFFFFF");
    addStepCard(slide, 3, "Chunk Content", "LangChain splits the text into manageable overlapping chunks.", { left: 640, top: topY, width, height }, "#FFFFFF");
    addStepCard(slide, 4, "Create Embeddings", "SentenceTransformers converts chunks into semantic vectors.", { left: 924, top: topY, width, height }, "#FFFFFF");
    addStepCard(slide, 5, "Store Vectors", "ChromaDB saves the embeddings for local retrieval.", { left: 214, top: bottomY, width, height }, "#FFFFFF");
    addStepCard(slide, 6, "Retrieve Context", "The query is embedded and matched to relevant chunks.", { left: 498, top: bottomY, width, height }, "#FFFFFF");
    addStepCard(slide, 7, "Generate Answer", "Ollama uses the retrieved evidence to answer or return the fallback.", { left: 782, top: bottomY, width, height }, "#FFFFFF");
  }

  {
    const slide = presentation.slides.add();
    addTitleBlock(slide, "Technology Stack", "Each layer of the solution uses open-source tools that can run without external APIs.", 5);
    const cards = [
      ["Frontend", "Streamlit", "Upload UI, chat interface, model settings, and session state."],
      ["PDF Processing", "PyMuPDF", "Fast page-wise text extraction from PDF documents."],
      ["RAG Orchestration", "LangChain", "Chunking, vector store integration, and LLM pipeline management."],
      ["Embeddings", "SentenceTransformers", "Local semantic embeddings with MiniLM or BGE-small."],
      ["Vector Store", "ChromaDB", "Persistent local storage and similarity search over chunks."],
      ["LLM", "Ollama", "Local inference with models such as Llama 3.2, Mistral, or Gemma."],
    ];
    cards.forEach((item, index) => {
      const col = index % 2;
      const row = Math.floor(index / 2);
      const left = 72 + col * 560;
      const top = 196 + row * 136;
      addPanel(slide, { left, top, width: 520, height: 112 }, "#FFFFFF");
      addText(slide, item[0], { left: left + 20, top: top + 16, width: 150, height: 22 }, { fontSize: 16, bold: true, color: palette.teal });
      addText(slide, item[1], { left: left + 20, top: top + 40, width: 220, height: 30 }, { fontSize: 24, bold: true, color: palette.navy });
      addText(slide, item[2], { left: left + 240, top: top + 20, width: 250, height: 64 }, { fontSize: 16, color: palette.slate });
    });
  }

  {
    const slide = presentation.slides.add();
    addTitleBlock(slide, "Application Architecture", "The architecture separates ingestion, retrieval, and generation into clear modules for maintainability.", 6);
    addPanel(slide, { left: 72, top: 228, width: 240, height: 170 }, palette.softAmber);
    addPanel(slide, { left: 382, top: 228, width: 240, height: 170 }, "#FFFFFF");
    addPanel(slide, { left: 692, top: 228, width: 240, height: 170 }, "#FFFFFF");
    addPanel(slide, { left: 1002, top: 228, width: 178, height: 170 }, palette.softTeal);
    addText(slide, "User Interface", { left: 104, top: 256, width: 180, height: 26 }, { fontSize: 24, bold: true, color: palette.navy, alignment: "center" });
    addText(slide, "Streamlit upload and chat screen", { left: 100, top: 304, width: 188, height: 50 }, { fontSize: 18, color: palette.slate, alignment: "center" });
    addText(slide, "Ingestion Layer", { left: 420, top: 256, width: 160, height: 26 }, { fontSize: 24, bold: true, color: palette.navy, alignment: "center" });
    addText(slide, "Save PDF, extract text, chunk content, generate embeddings", { left: 406, top: 296, width: 192, height: 66 }, { fontSize: 18, color: palette.slate, alignment: "center" });
    addText(slide, "Retrieval Layer", { left: 726, top: 256, width: 172, height: 26 }, { fontSize: 24, bold: true, color: palette.navy, alignment: "center" });
    addText(slide, "ChromaDB stores vectors and returns top relevant chunks", { left: 714, top: 296, width: 196, height: 66 }, { fontSize: 18, color: palette.slate, alignment: "center" });
    addText(slide, "LLM Layer", { left: 1030, top: 256, width: 120, height: 26 }, { fontSize: 24, bold: true, color: palette.navy, alignment: "center" });
    addText(slide, "Ollama generates the grounded answer", { left: 1022, top: 300, width: 136, height: 66 }, { fontSize: 18, color: palette.slate, alignment: "center" });
    addText(slide, "The design keeps each responsibility modular, which makes the app easier to debug, extend, and demonstrate.", { left: 148, top: 458, width: 984, height: 60 }, { fontSize: 22, color: palette.navy, alignment: "center" });
  }

  {
    const slide = presentation.slides.add();
    addTitleBlock(slide, "How The User Interacts With The System", "The app is simple enough for a short live demo but still shows the full RAG lifecycle.", 7);
    addPanel(slide, { left: 72, top: 206, width: 360, height: 298 }, "#FFFFFF");
    addPanel(slide, { left: 460, top: 206, width: 360, height: 298 }, "#FFFFFF");
    addPanel(slide, { left: 848, top: 206, width: 360, height: 298 }, "#FFFFFF");
    addText(slide, "1. Upload", { left: 100, top: 236, width: 120, height: 30 }, { fontSize: 24, bold: true, color: palette.navy });
    addBulletLines(slide, ["Choose a PDF file", "Set chunk size and model", "Click Process PDF"], 100, 286, 280, 19);
    addText(slide, "2. Index", { left: 488, top: 236, width: 120, height: 30 }, { fontSize: 24, bold: true, color: palette.navy });
    addBulletLines(slide, ["Text is extracted locally", "Embeddings are created", "Vectors are saved in ChromaDB"], 488, 286, 280, 19);
    addText(slide, "3. Ask And Answer", { left: 876, top: 236, width: 220, height: 30 }, { fontSize: 24, bold: true, color: palette.navy });
    addBulletLines(slide, ["User asks a question", "Relevant chunks are retrieved", "Ollama answers with source previews"], 876, 286, 280, 19);
    addText(slide, "If the answer is not supported by the PDF, the chatbot responds with the required fallback sentence instead of guessing.", { left: 132, top: 542, width: 1016, height: 52 }, { fontSize: 22, color: palette.navy, alignment: "center" });
  }

  {
    const slide = presentation.slides.add();
    addTitleBlock(slide, "Results And Learning Outcomes", "The final system demonstrates a practical local AI workflow from ingestion to grounded response generation.", 8);
    addMetricCard(slide, "What works", "End-to-end local RAG", "The app supports upload, indexing, retrieval, and local answer generation in one interface.", { left: 72, top: 214, width: 335, height: 164 }, "#FFFFFF");
    addMetricCard(slide, "Submission value", "Strong academic demo", "The project shows embeddings, vector databases, prompt grounding, and local model deployment.", { left: 472, top: 214, width: 335, height: 164 }, "#FFFFFF");
    addMetricCard(slide, "Practical benefit", "Privacy-friendly", "Documents stay on the machine after the model files are downloaded.", { left: 872, top: 214, width: 335, height: 164 }, "#FFFFFF");
    addPanel(slide, { left: 72, top: 420, width: 1136, height: 126 }, palette.softTeal);
    addBulletLines(
      slide,
      [
        "Retrieval-Augmented Generation",
        "Semantic embeddings and chunking",
        "Persistent vector databases",
        "Local LLM deployment with Ollama",
        "Prompt engineering for grounded answers",
      ],
      112,
      454,
      1020,
      20,
      palette.navy,
    );
  }

  {
    const slide = presentation.slides.add();
    addTitleBlock(slide, "Limitations And Challenges", "The current version works well for text PDFs but still has practical constraints worth discussing honestly.", 9);
    addPanel(slide, { left: 72, top: 206, width: 540, height: 316 }, "#FFFFFF");
    addPanel(slide, { left: 668, top: 206, width: 540, height: 316 }, "#FFFFFF");
    addText(slide, "Current limitations", { left: 102, top: 236, width: 250, height: 28 }, { fontSize: 24, bold: true, color: palette.navy });
    addBulletLines(
      slide,
      [
        "Scanned PDFs may require OCR support.",
        "Response quality depends on chunking and retrieval.",
        "Local inference speed depends on hardware.",
        "The fallback still depends on prompt obedience.",
      ],
      102,
      286,
      420,
      19,
    );
    addText(slide, "Development challenges", { left: 698, top: 236, width: 280, height: 28 }, { fontSize: 24, bold: true, color: palette.navy });
    addBulletLines(
      slide,
      [
        "Balancing answer quality with local stability.",
        "Managing Python compatibility for the ML stack.",
        "Keeping everything offline without paid APIs.",
        "Grounding broad questions such as document summaries.",
      ],
      698,
      286,
      420,
      19,
    );
  }

  {
    const slide = presentation.slides.add();
    addTitleBlock(slide, "Future Scope And Conclusion", "The project is already a complete local prototype and can be extended into a richer private-document assistant.", 10);
    addPanel(slide, { left: 72, top: 210, width: 500, height: 320 }, "#FFFFFF");
    addPanel(slide, { left: 636, top: 210, width: 572, height: 320 }, palette.softAmber);
    addText(slide, "Future enhancements", { left: 104, top: 240, width: 250, height: 28 }, { fontSize: 24, bold: true, color: palette.navy });
    addBulletLines(
      slide,
      [
        "OCR for scanned and image-based PDFs",
        "Multi-document knowledge bases",
        "Better citations and page-linked answers",
        "Optional FAISS backend",
        "Chat export and session history",
      ],
      104,
      290,
      400,
      19,
    );
    addText(slide, "Conclusion", { left: 666, top: 240, width: 180, height: 28 }, { fontSize: 24, bold: true, color: palette.navy });
    addText(
      slide,
      "The Local PDF Chatbot proves that a practical document Q&A system can be built without external APIs. By combining local embeddings, vector retrieval, and local LLM inference, the project delivers a privacy-friendly and academically meaningful example of end-to-end RAG.",
      { left: 666, top: 292, width: 500, height: 150 },
      { fontSize: 22, color: palette.navy },
    );
    addText(
      slide,
      "Thank you",
      { left: 666, top: 456, width: 500, height: 44 },
      { fontSize: 30, bold: true, color: palette.gold, alignment: "center" },
    );
  }

  for (const [index, slide] of presentation.slides.items.entries()) {
    const stem = `slide-${String(index + 1).padStart(2, "0")}`;
    const png = await presentation.export({ slide, format: "png", scale: 1 });
    await writeBlob(path.join(previewDir, `${stem}.png`), png);
  }

  const montage = await presentation.export({ format: "webp", montage: true, scale: 1 });
  await writeBlob(path.join(previewDir, "deck-montage.webp"), montage);

  const pptx = await PresentationFile.exportPptx(presentation);
  await pptx.save(deckPath);

  console.log(deckPath);
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
