"use strict";

const statusBox = document.getElementById("state-box");
const statusText = document.getElementById("status");
const retryButton = document.getElementById("retry");
const content = document.getElementById("team-content");
const memberList = document.getElementById("members");
const workflowList = document.getElementById("workflow");
const memberIds = ["tudou-lead", "tudou-product", "tudou-frontend", "tudou-backend", "tudou-qa"];
const memberRoles = ["技术负责人", "产品", "前端", "后端", "独立质量验证"];
const workflowIds = ["define", "develop", "integrate", "qa", "accept"];
const workflowTitles = ["产品定义", "前后端开发", "集成", "独立 QA", "Leader 验收"];
let loading = false;

function hasText(value) {
  return typeof value === "string" && value.trim().length > 0;
}

function isValidTeam(team) {
  return team !== null && typeof team === "object" &&
    team.name === "tudou-dev-team" && hasText(team.description) &&
    Array.isArray(team.members) && team.members.length === memberIds.length &&
    team.members.every((member, index) => member !== null && typeof member === "object" &&
      member.id === memberIds[index] && member.name === memberIds[index] &&
      member.role === memberRoles[index] && hasText(member.responsibility)) &&
    Array.isArray(team.workflow) && team.workflow.length === workflowIds.length &&
    team.workflow.every((step, index) => step !== null && typeof step === "object" &&
      step.id === workflowIds[index] && step.title === workflowTitles[index] && hasText(step.description));
}

function textElement(tag, className, text) {
  const element = document.createElement(tag);
  element.className = className;
  element.textContent = text;
  return element;
}

function renderTeam(team) {
  document.getElementById("team-name").textContent = team.name;
  document.getElementById("team-description").textContent = team.description;
  const members = team.members.map((member, index) => {
    const card = document.createElement("li");
    card.className = "member-card";
    const number = textElement("span", "member-index", `TEAM / 0${index + 1}`);
    number.setAttribute("aria-hidden", "true");
    card.append(number, textElement("h3", "", member.role),
      textElement("p", "member-name", member.name),
      textElement("p", "member-responsibility", member.responsibility));
    return card;
  });
  const steps = team.workflow.map((step, index) => {
    const item = document.createElement("li");
    item.className = "workflow-step";
    const number = textElement("span", "step-index", String(index + 1).padStart(2, "0"));
    number.setAttribute("aria-hidden", "true");
    item.append(number, textElement("h3", "", step.title), textElement("p", "", step.description));
    return item;
  });
  memberList.replaceChildren(...members);
  workflowList.replaceChildren(...steps);
}

async function loadTeam() {
  if (loading) return;
  loading = true;
  content.hidden = true;
  statusBox.dataset.state = "loading";
  statusBox.setAttribute("aria-busy", "true");
  statusText.textContent = "正在加载团队信息…";
  const retryHadFocus = document.activeElement === retryButton;
  retryButton.disabled = true;
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), 8000);
  try {
    const response = await fetch("/api/team", {
      signal: controller.signal,
      cache: "no-store",
      headers: { Accept: "application/json" }
    });
    if (!response.ok) throw new Error("HTTP failure");
    const team = await response.json();
    if (!isValidTeam(team)) throw new Error("Invalid team response");
    renderTeam(team);
    content.hidden = false;
    statusBox.dataset.state = "success";
    statusText.textContent = "团队信息已加载。";
    const restoreFocus = retryHadFocus && [document.body, retryButton].includes(document.activeElement);
    retryButton.hidden = true;
    if (restoreFocus) {
      const heading = document.getElementById("members-heading");
      heading.setAttribute("tabindex", "-1");
      heading.focus();
    }
  } catch {
    statusBox.dataset.state = "error";
    statusText.textContent = "团队信息暂时无法加载，请重试。";
    retryButton.hidden = false;
  } finally {
    clearTimeout(timeoutId);
    statusBox.setAttribute("aria-busy", "false");
    retryButton.disabled = false;
    loading = false;
  }
}

retryButton.addEventListener("click", loadTeam);
loadTeam();
