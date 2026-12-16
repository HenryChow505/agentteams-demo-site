"use strict";

const memberIds = ["haihai-lead", "haihai-product", "haihai-frontend", "haihai-backend", "haihai-qa"];
const memberRoles = ["技术负责人", "产品", "前端", "后端", "独立质量验证"];
const workflowIds = ["define", "develop", "integrate", "qa", "accept"];
const hasText = value => typeof value === "string" && value.trim().length > 0;
const textArray = value => Array.isArray(value) && value.every(hasText);
const unique = values => new Set(values).size === values.length;

function validMember(member) {
  return member !== null && typeof member === "object" && memberIds.includes(member.id) &&
    member.name === member.id && member.role === memberRoles[memberIds.indexOf(member.id)] &&
    [member.responsibility, member.personality, member.avatarAlt].every(hasText) &&
    textArray(member.capabilities) && member.capabilities.length > 0 &&
    member.avatar === `/static/avatars/${member.id}.svg` && member.detailUrl === `/members/${member.id}` &&
    Array.isArray(member.collaborations) && member.collaborations.length > 0 &&
    member.collaborations.every(relation => relation && memberIds.includes(relation.memberId) &&
      relation.memberId !== member.id && hasText(relation.description)) &&
    unique(member.collaborations.map(relation => relation.memberId));
}

function validList(kind, payload) {
  if (!payload || !Array.isArray(payload[kind])) return false;
  const rows = payload[kind];
  if (!unique(rows.map(row => row && row.id))) return false;
  if (kind === "members") return rows.every(validMember);
  if (kind === "workflow") return rows.length <= workflowIds.length && rows.every((step, index) => step &&
    Number.isInteger(step.order) && step.order >= 1 && step.order <= workflowIds.length &&
    workflowIds[step.order - 1] === step.id && (index === 0 || step.order > rows[index - 1].order) &&
    hasText(step.title) && hasText(step.description) &&
    Array.isArray(step.participants) && step.participants.length > 0 &&
    step.participants.every(id => memberIds.includes(id)) && unique(step.participants));
  return rows.every(project => project && project.id === "agentteams-demo-site-v1" &&
    [project.title, project.summary, project.baselineCommit, project.baselineArchiveSha256].every(hasText) &&
    [project.features, project.evidence, project.limitations].every(textArray));
}

function element(tag, className, text) {
  const node = document.createElement(tag);
  node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function link(text, href, className = "text-link") {
  const node = element("a", className, text);
  node.href = href;
  return node;
}

function avatar(member) {
  const node = element("img", "avatar");
  node.src = member.avatar;
  node.alt = member.avatarAlt;
  node.width = 160;
  node.height = 160;
  return node;
}

function roleLabel(id) {
  return `${memberRoles[memberIds.indexOf(id)]} · ${id}`;
}

function memberCard(member, index) {
  const card = element("li", `member-card tone-${memberIds.indexOf(member.id)}`);
  const top = element("div", "card-top");
  top.append(element("span", "micro", `成员 / ${String(index + 1).padStart(2, "0")}`));
  card.append(top, avatar(member), element("h3", "", member.role), element("p", "member-name", member.name), element("p", "personality", member.personality),
    element("p", "card-description", member.responsibility), link(`查看 ${member.name} 详情 ↗`, member.detailUrl));
  return card;
}

function workflowStep(step) {
  const item = element("li", "workflow-step");
  item.append(element("span", "step-number", String(step.order).padStart(2, "0")), element("h3", "", step.title),
    element("p", "", step.description));
  const people = element("ul", "participants");
  for (const id of step.participants) {
    const person = element("li", "");
    person.append(link(roleLabel(id), `/members/${id}`));
    people.append(person);
  }
  item.append(people);
  return item;
}

function textList(title, values, className = "") {
  const section = element("section", className);
  const list = element("ul", "bullet-list");
  for (const value of values) list.append(element("li", "", value));
  section.append(element("h3", "", title), list);
  return section;
}

function projectCard(project) {
  const item = element("li", "project-card");
  const intro = element("div", "project-intro");
  intro.append(element("span", "micro", "CASE 01 / 首版项目"), element("h3", "", project.title),
    element("p", "", project.summary), element("p", "commit", `基线提交 / ${project.baselineCommit}`));
  const proof = element("div", "project-proof");
  proof.append(textList("已实现功能", project.features), textList("核验依据", project.evidence), textList("适用边界", project.limitations));
  const source = element("details", "source-details");
  source.append(element("summary", "", "查看基线压缩包 SHA256"), element("p", "hash", project.baselineArchiveSha256));
  item.append(intro, proof, source);
  return item;
}

function renderDetail(member) {
  document.title = `${member.role} · ${member.name} | 海海开发团队`;
  const profile = element("div", `profile tone-${memberIds.indexOf(member.id)}`);
  const copy = element("div", "profile-copy");
  copy.append(element("p", "eyebrow", "认识一位数字同事"), element("h2", "", member.role),
    element("p", "member-name", member.name), element("p", "personality", member.personality));
  profile.append(avatar(member), copy);
  const responsibility = element("section", "detail-responsibility");
  responsibility.append(element("h3", "", "职责"), element("p", "", member.responsibility));
  const relations = element("section", "relations");
  relations.append(element("h3", "", "协作关系"));
  const list = element("ul", "relation-list");
  for (const relation of member.collaborations) {
    const item = element("li", "");
    item.append(link(roleLabel(relation.memberId), `/members/${relation.memberId}`), element("p", "", relation.description));
    list.append(item);
  }
  relations.append(list);
  return [profile, responsibility, textList("专业能力", member.capabilities, "detail-capabilities"), relations];
}

function attachSection(kind, url, detailId = null) {
  const state = document.getElementById(`${kind}-state`);
  const status = document.getElementById(`${kind}-status`);
  const retry = document.getElementById(`${kind}-retry`);
  const list = document.getElementById(`${kind}-list`);
  const heading = document.getElementById(`${kind}-heading`);
  const labels = {members: "成员信息", workflow: "协作流程", projects: "项目案例", detail: "成员详情"};
  const empty = {members: "暂无成员信息。", workflow: "暂无协作流程。", projects: "暂无项目案例。"};
  let busy = false;
  let generation = 0;
  let attempted = false;

  async function load() {
    if (busy) return;
    busy = true;
    const sequence = ++generation;
    const wasRetry = attempted;
    attempted = true;
    const hadFocus = document.activeElement === retry;
    retry.disabled = true;
    retry.textContent = wasRetry ? "正在重试…" : "重试";
    state.hidden = false;
    state.setAttribute("aria-busy", "true");
    status.textContent = `正在加载${labels[kind]}…`;
    list.replaceChildren();
    const controller = new AbortController();
    let timedOut = false;
    const timer = setTimeout(() => { timedOut = true; controller.abort(); }, 8000);
    try {
      const response = await fetch(url, {signal: controller.signal, cache: "no-store", headers: {Accept: "application/json"}});
      if (sequence !== generation || controller.signal.aborted) return;
      if (!response.ok) {
        if (kind === "detail" && [400, 404].includes(response.status)) {
          status.textContent = response.status === 404 ? "未找到这位成员。" : "成员地址无效，请返回首页。";
          retry.hidden = true;
          return;
        }
        throw new Error("Request failed");
      }
      const payload = await response.json();
      if (sequence !== generation || controller.signal.aborted) return;
      if (kind === "detail") {
        if (!payload || !validMember(payload.member) || payload.member.id !== detailId) throw new Error("Invalid member");
        list.replaceChildren(...renderDetail(payload.member));
      } else {
        if (!validList(kind, payload)) throw new Error("Invalid list");
        if (payload[kind].length === 0) {
          status.textContent = empty[kind];
          retry.hidden = false;
          return;
        }
        const renderer = {members: memberCard, workflow: workflowStep, projects: projectCard}[kind];
        list.replaceChildren(...payload[kind].map(renderer));
      }
      status.textContent = `${labels[kind]}已加载。`;
      const restore = hadFocus && [document.body, retry].includes(document.activeElement);
      retry.hidden = true;
      if (restore) {
        heading.setAttribute("tabindex", "-1");
        heading.focus();
      }
    } catch {
      if (sequence !== generation) return;
      status.textContent = timedOut ? "请求超时，请重试。" : "信息暂时无法加载，请重试。";
      retry.hidden = false;
    } finally {
      if (sequence === generation) {
        clearTimeout(timer);
        state.setAttribute("aria-busy", "false");
        retry.disabled = false;
        retry.textContent = "重试";
        busy = false;
      }
    }
  }
  retry.addEventListener("click", load);
  load();
}

if (document.body.dataset.page === "member") {
  let id = "";
  try {
    const match = /^\/members\/([^/]*)$/.exec(location.pathname);
    id = match ? decodeURIComponent(match[1]) : "";
  } catch { id = ""; }
  if (!/^[a-z0-9-]{1,64}$/.test(id)) {
    document.getElementById("detail-state").hidden = false;
    document.getElementById("detail-status").textContent = "成员地址无效，请返回首页。";
    document.getElementById("detail-state").setAttribute("aria-busy", "false");
    document.getElementById("detail-retry").hidden = true;
  } else {
    attachSection("detail", `/api/members/${id}`, id);
  }
} else {
  for (const kind of ["members", "workflow", "projects"]) attachSection(kind, `/api/${kind}`);
}
