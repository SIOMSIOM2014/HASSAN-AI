import worker from "../backend/worker.js";
import assert from "node:assert/strict";

const env = { AI: { run: async (model, input) => {
  if (model === "@cf/meta/llama-guard-3-8b") return { response: "safe" };
  return { response: "مرحباً، أنا حسن AI." };
} } };

const health = await worker.fetch(new Request("https://test.example/health"), env);
assert.equal(health.status, 200);
assert.equal((await health.json()).ok, true);

const capabilities = await worker.fetch(new Request("https://test.example/capabilities"), env);
const report = await capabilities.json();
assert.equal(capabilities.status, 200);
assert.equal(report.product, "HASSAN AI");
assert.ok(report.features.some(feature => feature.id === "web-search"));
assert.ok(report.features.some(feature => feature.id === "social-publishing"));

const models = await worker.fetch(new Request("https://test.example/models"), env);
assert.equal(models.status, 200);
assert.ok((await models.json()).models.length >= 1);

const chat = await worker.fetch(new Request("https://test.example/chat", {
  method: "POST",
  headers: { "content-type": "application/json", "cf-connecting-ip": "test-chat" },
  body: JSON.stringify({ message: "مرحبا", history: [{ role: "user", content: "مرحبا" }] })
}), env);
assert.equal(chat.status, 200);
assert.match((await chat.json()).reply, /حسن AI/);

const badModel = await worker.fetch(new Request("https://test.example/chat", {
  method: "POST",
  headers: { "content-type": "application/json", "cf-connecting-ip": "test-model" },
  body: JSON.stringify({ message: "hello", model: "unapproved-paid-model" })
}), env);
assert.equal(badModel.status, 400);

const images = await worker.fetch(new Request("https://test.example/images", {
  method: "POST",
  headers: { "content-type": "application/json", "cf-connecting-ip": "test-image" },
  body: JSON.stringify({ prompt: "test" })
}), env);
assert.equal(images.status, 503);

console.log("Backend smoke tests passed: health, capabilities, models, chat, model allow-list, and safe image-unavailable response.");
