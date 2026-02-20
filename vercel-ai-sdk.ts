import * as path from "path";
import { fileURLToPath } from "url";
import * as dotenv from "dotenv";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
dotenv.config({ path: path.join(__dirname, "..", ".env") });

import * as ai from "ai";
import { tool, stepCountIs } from "ai";
import { openai } from "@ai-sdk/openai";
import { z } from "zod";
import { Client } from "langsmith";
import { traceable } from "langsmith/traceable";
import { wrapAISDK } from "langsmith/experimental/vercel";

const client = new Client();

// Wrap AI SDK for LangSmith tracing
const { generateText } = wrapAISDK(ai, { client });


// 1. Define a custom tool
const getHoroscope = tool({
  description: "Get today's horoscope for an astrological sign.",
  inputSchema: z.object({
    sign: z.string().describe("An astrological sign like Taurus or Aquarius"),
  }),
  execute: async ({ sign }) => `${sign}: Next Tuesday you will befriend a baby otter.`,
});


// 2. Create a traceable wrapper
const main = traceable(async (input: string) => {
  const { text } = await generateText({
    model: openai("gpt-4.1-mini"),
    prompt: input,
    tools: { getHoroscope },
    stopWhen: stepCountIs(5),
  });
  console.log(text);
  return text;
}, { name: "Vercel AI SDK", client });


// 3. Run the agent and flush traces
try {
  await main("What is my horoscope? I am an Aquarius.");
} finally {
  await client.awaitPendingTraceBatches();
}
