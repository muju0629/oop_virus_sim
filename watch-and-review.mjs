/**
 * watch-and-review.mjs
 * 파일 변경 감지 → Claude API 자동 리뷰
 *
 * 사용법:
 *   1. ANTHROPIC_API_KEY 환경변수 설정
 *   2. node watch-and-review.mjs
 */

import fs from "fs";
import path from "path";
import { execSync } from "child_process";

// ─────────────────────────────────────────
// 설정
// ─────────────────────────────────────────
const PROJECT_ROOT = "/Users/muju/Coding/Main-project/OOP/virus_sim_2";
const WATCH_DIRS = ["src"];
const EXTENSIONS = [".ts", ".tsx", ".css"];
const DEBOUNCE_MS = 1500; // 저장 후 1.5초 대다 한 번만 리뷰
const API_KEY = process.env.ANTHROPIC_API_KEY;

if (!API_KEY) {
  console.error("❌ ANTHROPIC_API_KEY 환경변수가 없어.");
  console.error(
    '   터미널에서: export ANTHROPIC_API_KEY="sk-ant-..." 후 다시 실행해줘'
  );
  process.exit(1);
}

// ─────────────────────────────────────────
// Claude API 호출
// ─────────────────────────────────────────
async function reviewWithClaude(filePath, fileContent) {
  const relPath = path.relative(PROJECT_ROOT, filePath);

  const prompt = `
너는 숙련된 TypeScript/React 코드 리뷰어야.
아래는 팬데믹 의사결정 게임(UV-27 바이러스 시뮬레이션)의 파일이야.

파일 경로: ${relPath}

\`\`\`typescript
${fileContent}
\`\`\`

다음 항목만 간결하게 리뷰해줘 (없으면 생략):
1. 🐛 버그 / 런타임 오류 가능성
2. ⚡ 성능 문제 (불필요한 리렌더링, 무거운 루프 등)
3. 🎮 게임 로직 이상한 점 (밸런스, 수치 오류 등)
4. 🔧 간단히 고칠 수 있는 개선점

문제 없으면 "✅ 이상 없음" 한 줄만 출력해.
`.trim();

  const res = await fetch("https://api.anthropic.com/v1/messages", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "x-api-key": API_KEY,
      "anthropic-version": "2023-06-01",
    },
    body: JSON.stringify({
      model: "claude-sonnet-4-20250514",
      max_tokens: 1024,
      messages: [{ role: "user", content: prompt }],
    }),
  });

  if (!res.ok) {
    const err = await res.text();
    throw new Error(`API 오류 ${res.status}: ${err}`);
  }

  const data = await res.json();
  return data.content?.[0]?.text ?? "(응답 없음)";
}

// ─────────────────────────────────────────
// 파일 감시
// ─────────────────────────────────────────
const debounceTimers = new Map();

function handleChange(eventType, filePath) {
  if (!EXTENSIONS.some((ext) => filePath.endsWith(ext))) return;
  if (!fs.existsSync(filePath)) return;

  // 짧은 시간 안에 여러 번 저장해도 한 번만 리뷰
  if (debounceTimers.has(filePath)) {
    clearTimeout(debounceTimers.get(filePath));
  }

  const timer = setTimeout(async () => {
    debounceTimers.delete(filePath);
    const relPath = path.relative(PROJECT_ROOT, filePath);
    const content = fs.readFileSync(filePath, "utf-8");

    console.log(`\n${"─".repeat(60)}`);
    console.log(`📝 변경 감지: ${relPath}`);
    console.log(`⏳ Claude 리뷰 중...`);

    try {
      const review = await reviewWithClaude(filePath, content);
      console.log(`\n📋 리뷰 결과:\n${review}`);
    } catch (e) {
      console.error(`❌ 리뷰 실패: ${e.message}`);
    }
  }, DEBOUNCE_MS);

  debounceTimers.set(filePath, timer);
}

function watchDir(dirPath) {
  if (!fs.existsSync(dirPath)) return;

  fs.watch(dirPath, { recursive: true }, (eventType, filename) => {
    if (!filename) return;
    handleChange(eventType, path.join(dirPath, filename));
  });

  console.log(`👁  감시 중: ${path.relative(PROJECT_ROOT, dirPath)}/`);
}

// ─────────────────────────────────────────
// 시작
// ─────────────────────────────────────────
console.log("🦠 UV-27 코드 리뷰어 시작");
console.log(`📁 프로젝트: ${PROJECT_ROOT}`);
console.log("─".repeat(60));

for (const dir of WATCH_DIRS) {
  watchDir(path.join(PROJECT_ROOT, dir));
}

console.log("\n✅ 준비 완료 — Codex에서 파일 저장하면 자동으로 리뷰해줄게!\n");
