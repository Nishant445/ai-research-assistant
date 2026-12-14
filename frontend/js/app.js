
"use strict";

const API_BASE = "/api/v1";

const elements = {

    historyList: document.getElementById("history-list"),

    historySearch: document.getElementById("history-search"),

    historyCount: document.getElementById("history-count"),

    refreshHistoryButton: document.getElementById("refresh-history-btn"),

    savedReportView: document.getElementById("saved-report-view"),

    emptyState: document.getElementById("empty-state"),

    loadingState: document.getElementById("loading-state"),

    reportResult: document.getElementById("report-result"),

    resultsSection: document.getElementById("results-section"),

    researchForm: document.getElementById("research-form"),
    researchTopic: document.getElementById("research-topic"),
    characterCount: document.getElementById("character-count"),

    generateButton: document.getElementById("generate-btn"),

    newResearchButton: document.getElementById("new-research-btn"),
    historyButton: document.getElementById("history-btn"),

    researchView: document.getElementById("research-view"),
    historyView: document.getElementById("history-view"),

    statusDot: document.getElementById("status-dot"),
    systemStatus: document.getElementById("system-status"),

    errorMessage: document.getElementById("error-message")


};

let isResearching = false;
let currentResearch = null;

let researchHistory = [];
let isHistoryLoading = false;
let historyLoadFailed = false;
let savedReportRequestId = 0;

function updateCharacterCount() {

    const length = elements.researchTopic.value.length;

    elements.characterCount.textContent =
        `${length} / 500`;
}


function switchView(view) {

    const isResearch = view === "research";

    elements.researchView.hidden = !isResearch;
    elements.historyView.hidden = isResearch;

    elements.newResearchButton.classList.toggle(
        "active",
        isResearch
    );

    elements.historyButton.classList.toggle(
        "active",
        !isResearch
    );

}


async function checkSystemHealth() {

    try {

        const response = await fetch(
            `${API_BASE}/health`
        );

        if (!response.ok) {
            throw new Error("Backend unavailable");
        }

        const data = await response.json();

        if (data.status !== "healthy") {
            throw new Error("Backend unhealthy");
        }

        elements.systemStatus.textContent =
            "Backend operational";

        elements.statusDot.className =
            "status-dot online";

    } catch (error) {

        elements.systemStatus.textContent =
            "Backend unavailable";

        elements.statusDot.className =
            "status-dot offline";

        console.error("Health check failed:", error);

    }

}



async function handleResearchSubmit(event) {

    event.preventDefault();

    if (isResearching) {
        return;
    }

    clearError();

    const topic = elements.researchTopic.value.trim();

    if (topic.length < 5 || topic.length > 500) {

        showError(
            "Please enter a topic between 5 and 500 characters."
        );

        return;

    }

    currentResearch = null;

    setLoading(true);
    const startTime = performance.now();

    elements.resultsSection.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });

    try {

        const result = await generateResearch(topic);

        result.execution_time_seconds =
            (performance.now() - startTime) / 1000;

        renderResearchResult(result);

    } catch (error) {

        console.error("Research generation failed:", error);

        showError(
            error.message || "Unable to generate research."
        );

        elements.emptyState.hidden = false;

        elements.reportResult.hidden = true;

    } finally {

        setLoading(false);

    }

}


function showError(message) {

    elements.errorMessage.textContent = message;

    elements.errorMessage.hidden = false;

    elements.errorMessage.scrollIntoView({
        behavior: "smooth",
        block: "center"
    });

}


function clearError() {

    elements.errorMessage.textContent = "";

    elements.errorMessage.hidden = true;
}
function setLoading(loading) {

    isResearching = loading;

    elements.generateButton.disabled = loading;

    elements.researchTopic.disabled = loading;
    elements.historyButton.disabled = loading;
    elements.newResearchButton.disabled = loading;

    elements.generateButton.textContent = loading
        ? "Researching..."
        : "Generate Research →";

    elements.loadingState.hidden = !loading;

    if (loading) {

        elements.emptyState.hidden = true;

        elements.reportResult.hidden = true;

    }
}

async function getErrorMessage(response) {

    try {

        const data = await response.json();

        if (typeof data.detail === "string") {
            return data.detail;
        }

        if (Array.isArray(data.detail)) {

            return data.detail
                .map(item => item.msg)
                .join(". ");

        }

    } catch (error) {

        console.error("Unable to parse API error:", error);

    }

    return `Request failed with status ${response.status}`;
}



function initialize() {

    elements.researchTopic.addEventListener(
        "input",
        updateCharacterCount
    );

    elements.newResearchButton.addEventListener(
        "click",
        resetResearch
    );

    elements.historyButton.addEventListener(
        "click",
        () => {

            switchView("history");

            loadResearchHistory();

        }
    );

    elements.historySearch.addEventListener(
        "input",
        renderHistory
    );

    elements.refreshHistoryButton.addEventListener(
        "click",
        loadResearchHistory
    );

    elements.researchForm.addEventListener(
        "submit",
        handleResearchSubmit
    );

    updateCharacterCount();

    checkSystemHealth();

    initializeExampleTopics();

}

async function generateResearch(topic) {

    const response = await fetch(

        `${API_BASE}/research`,

        {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                topic: topic
            })
        }

    );

    if (!response.ok) {

        const message = await getErrorMessage(response);

        throw new Error(message);

    }

    return await response.json();
}


function renderResearchResult(data) {

    currentResearch = data;

    elements.reportResult.replaceChildren();

    const approved =
        data.status === "completed" &&
        data.review?.approved === true;

    const header = document.createElement("div");

    header.className = "report-header";

    const title = document.createElement("h2");

    title.textContent = data.topic;

    const status = document.createElement("span");

    status.className = approved
        ? "report-status approved"
        : "report-status unapproved";

    status.textContent = approved
        ? "Review Passed"
        : "Unapproved Draft";

    header.append(title, status);

    const metrics = document.createElement("div");

    metrics.className = "report-metrics";

    const metricData = [
        ["Research tasks", data.plan?.tasks?.length ?? 0],
        ["Sources collected", data.sources?.length ?? 0],
        ["Revisions", data.revision_count ?? 0]
    ];

    if (Number.isFinite(data.execution_time_seconds)) {

        metricData.push([
            "Execution time",
            `${data.execution_time_seconds.toFixed(1)}s`
        ]);

    }

    for (const [label, value] of metricData) {

        const card = document.createElement("div");

        card.className = "metric-card";

        const number = document.createElement("strong");

        number.textContent = value;

        const description = document.createElement("span");

        description.textContent = label;

        card.append(number, description);

        metrics.appendChild(card);

    }

    const resultTabs = createResultTabs(data);
    elements.reportResult.append(
        header,
        metrics
    );

    const reportActions = approved
        ? createDownloadButtons(data)
        : document.createElement("div");

    reportActions.className = "download-actions";

    reportActions.appendChild(
        createCopyButton(
            approved
                ? data.report
                : "UNAPPROVED DRAFT\n\n" + data.report
        )
    );

    elements.reportResult.appendChild(reportActions);

    elements.reportResult.appendChild(resultTabs);

    elements.emptyState.hidden = true;

    elements.reportResult.hidden = false;

}


function createResearchPlan(plan) {

    const container = document.createElement("div");

    container.className = "detail-section";

    const heading = document.createElement("h3");

    heading.textContent = "Research objective";

    const objective = document.createElement("p");

    objective.className = "objective-text";

    objective.textContent =
        plan?.objective || "No objective available.";

    container.append(heading, objective);

    const tasks = plan?.tasks ?? [];

    tasks.forEach((task, index) => {

        const card = document.createElement("article");

        card.className = "detail-card";

        const number = document.createElement("span");

        number.className = "task-number";

        number.textContent = `TASK ${index + 1}`;

        const title = document.createElement("h3");

        title.textContent = task.title;

        const description = document.createElement("p");

        description.textContent = task.objective;

        const query = document.createElement("div");

        query.className = "search-query";

        query.textContent = `Search query: ${task.query}`;

        card.append(
            number,
            title,
            description,
            query
        );

        container.appendChild(card);

    });

    return container;

}

function createSourceCards(sources) {

    const container = document.createElement("div");

    container.className = "detail-section";

    const description = document.createElement("p");

    description.className = "objective-text";

    description.textContent =
        "Sources collected and ranked during research. " +
        "Quality scores are heuristic estimates, " +
        "not guarantees of credibility.";

    container.appendChild(description);

    if (!sources?.length) {

        const empty = document.createElement("p");

        empty.textContent = "No sources available.";

        container.appendChild(empty);

        return container;

    }

    for (const source of sources) {

        const card = document.createElement("article");

        card.className = "detail-card source-card";

        const identifier = document.createElement("span");

        identifier.className = "task-number";

        identifier.textContent =
            `SOURCE ${source.source_id ?? "—"}`;

        const title = document.createElement("h3");

        title.textContent = source.title;

        const domain = document.createElement("p");

        domain.className = "source-domain";

        domain.textContent = source.domain || "External source";

        card.append(identifier, title, domain);

        const scores = [
            ["Search relevance", source.relevance_score],
            ["Heuristic quality", source.quality_score]
        ];

        for (const [label, score] of scores) {

            const value = Math.max(
                0,
                Math.min(1, Number(score) || 0)
            );

            const percentage = Math.round(value * 100);

            const scoreLabel = document.createElement("p");

            scoreLabel.className = "score-label";

            scoreLabel.textContent =
                `${label}: ${percentage}%`;

            const track = document.createElement("div");

            track.className = "score-track";

            const fill = document.createElement("div");

            fill.className = "score-fill";

            fill.style.width = `${percentage}%`;

            track.appendChild(fill);

            card.append(scoreLabel, track);

        }

        try {

            const url = new URL(source.url);

            if (["http:", "https:"].includes(url.protocol)) {

                const link = document.createElement("a");

                link.className = "source-link";

                link.href = url.href;

                link.target = "_blank";

                link.rel = "noopener noreferrer";

                link.textContent = "Visit original source ↗";

                card.appendChild(link);

            }

        } catch {

            // Ignore malformed source URLs.

        }

        container.appendChild(card);

    }

    return container;

}

function createResultTabs(data) {

    const container = document.createElement("div");

    const navigation = document.createElement("div");

    navigation.className = "result-tabs";

    const content = document.createElement("div");

    content.className = "tab-content";

    const tabs = [
        {
            label: "Report",
            render: () => renderMarkdown(data.report)
        },
        {
            label: "Research Plan",
            render: () => createResearchPlan(data.plan)
        },
        {
            label: `Sources (${data.sources?.length ?? 0})`,
            render: () => createSourceCards(data.sources)
        },
        {
            label: "Review",
            render: () => createReviewPanel(data)
        }
    ];

    function activateTab(index) {

        for (const [i, button] of
            Array.from(navigation.children).entries()) {

            button.classList.toggle(
                "active",
                i === index
            );

            button.setAttribute(
                "aria-pressed",
                String(i === index)
            );

        }

        content.replaceChildren(
            tabs[index].render()
        );

    }

    tabs.forEach((tab, index) => {

        const button = document.createElement("button");

        button.type = "button";

        button.className = "result-tab";

        button.textContent = tab.label;

        button.addEventListener(
            "click",
            () => activateTab(index)
        );

        navigation.appendChild(button);

    });

    container.append(navigation, content);

    activateTab(0);

    return container;

}


function createDownloadButtons(data) {

    const container = document.createElement("div");

    container.className = "download-actions";

    const formats = [
        {
            label: "Download PDF",
            url: data.pdf_download_url,
            className: "download-btn pdf-btn"
        },
        {
            label: "Download Markdown",
            url: data.markdown_download_url,
            className: "download-btn"
        }
    ];

    for (const format of formats) {

        if (!format.url) {
            continue;
        }

        try {

            const url = new URL(
                format.url,
                window.location.origin
            );

            if (
                url.origin !== window.location.origin ||
                !/^\/api\/v1\/reports\/[a-f0-9]{32}\/download\/(md|pdf)$/
                    .test(url.pathname)
            ) {
                continue;
            }

            const link = document.createElement("a");

            link.className = format.className;

            link.href = url.href;

            link.textContent = format.label;

            link.setAttribute("download", "");

            container.appendChild(link);

        } catch {

            // Ignore invalid download URLs.

        }

    }

    return container;

}


async function loadResearchHistory() {

    if (isHistoryLoading) {
        return;
    }

    isHistoryLoading = true;
    historyLoadFailed = false;

    elements.refreshHistoryButton.disabled = true;

    elements.historyList.replaceChildren();

    const loading = document.createElement("p");

    loading.className = "history-message";

    loading.textContent = "Loading research history...";

    elements.historyList.appendChild(loading);

    try {

        const response = await fetch(
            `${API_BASE}/reports`,
            { cache: "no-store" }
        );

        if (!response.ok) {

            throw new Error(
                await getErrorMessage(response)
            );

        }

        const reports = await response.json();

        researchHistory = Array.isArray(reports)
            ? reports
            : [];

    } catch (error) {

        historyLoadFailed = true;

        researchHistory = [];

        elements.historyCount.textContent =
            "History unavailable";

        loading.textContent =
            error.message || "Unable to load research history.";

        console.error("History request failed:", error);

    } finally {

        isHistoryLoading = false;

        elements.refreshHistoryButton.disabled = false;

        if (!historyLoadFailed) {
            renderHistory();
        }

    }

}

function formatDate(value) {

    const date = new Date(value);

    if (Number.isNaN(date.getTime())) {
        return "Date unavailable";
    }

    return new Intl.DateTimeFormat("en", {
        dateStyle: "medium",
        timeStyle: "short"
    }).format(date);

}


function renderHistory() {

    if (isHistoryLoading || historyLoadFailed) {
        return;
    }

    const searchTerm = elements.historySearch.value
        .trim()
        .toLowerCase();

    const filteredReports = researchHistory.filter(
        report => report.topic
            .toLowerCase()
            .includes(searchTerm)
    );

    elements.historyList.replaceChildren();

    elements.historyCount.textContent =
        `${filteredReports.length} of ${researchHistory.length} reports`;

    if (!filteredReports.length) {

        const empty = document.createElement("div");

        empty.className = "panel empty-state";

        const heading = document.createElement("h3");

        heading.textContent = searchTerm
            ? "No matching reports"
            : "No research reports yet";

        const description = document.createElement("p");

        description.textContent = searchTerm
            ? "Try searching for a different topic."
            : "Generate an approved report to build your research library.";

        empty.append(heading, description);

        elements.historyList.appendChild(empty);

        return;

    }

    for (const report of filteredReports) {

        const card = document.createElement("article");

        card.className = "history-card";

        const header = document.createElement("div");

        header.className = "history-card-header";

        const information = document.createElement("div");

        const title = document.createElement("h3");

        title.textContent = report.topic;

        const date = document.createElement("p");

        date.className = "history-date";

        date.textContent = formatDate(report.created_at);

        information.append(title, date);

        const status = document.createElement("span");

        status.className = report.status === "completed"
            ? "report-status approved"
            : "report-status unapproved";

        status.textContent = report.status === "completed"
            ? "Completed"
            : report.status;

        header.append(information, status);

        const actions = document.createElement("div");

        actions.className = "history-actions";

        const viewButton = document.createElement("button");

        viewButton.type = "button";

        viewButton.className = "secondary-btn";

        viewButton.textContent = "View Report";

        viewButton.addEventListener(
            "click",
            () => openSavedReport(report.report_id)
        );

        actions.appendChild(viewButton);

        const reportId = encodeURIComponent(report.report_id);

        const downloadButtons = createDownloadButtons({

            pdf_download_url:
                `${API_BASE}/reports/${reportId}/download/pdf`,

            markdown_download_url:
                `${API_BASE}/reports/${reportId}/download/md`

        });

        actions.appendChild(downloadButtons);

        card.append(header, actions);

        elements.historyList.appendChild(card);

    }

}


async function openSavedReport(reportId) {

    const requestId = ++savedReportRequestId;

    const container = elements.savedReportView;

    container.hidden = false;

    container.replaceChildren();

    const loading = document.createElement("p");

    loading.className = "history-message";

    loading.textContent = "Opening saved report...";

    container.appendChild(loading);

    container.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });

    try {

        const response = await fetch(
            `${API_BASE}/reports/${encodeURIComponent(reportId)}`
        );

        if (!response.ok) {

            throw new Error(
                await getErrorMessage(response)
            );

        }

        const report = await response.json();

        // Ignore older requests when another report
        // has been selected in the meantime.
        if (requestId !== savedReportRequestId) {
            return;
        }

        container.replaceChildren();

        const header = document.createElement("div");

        header.className = "report-header";

        const title = document.createElement("h2");

        title.textContent = report.topic;

        const closeButton = document.createElement("button");

        closeButton.type = "button";

        closeButton.className = "secondary-btn";

        closeButton.textContent = "Close Report";

        closeButton.addEventListener("click", () => {

            savedReportRequestId++;

            container.hidden = true;

            container.replaceChildren();

        });

        header.append(title, closeButton);

        const metadata = document.createElement("p");

        metadata.className = "history-date";

        metadata.textContent =
            `Generated: ${formatDate(report.created_at)}`;

        const downloadButtons =
            createDownloadButtons(report);

        downloadButtons.appendChild(
            createCopyButton(report.content)
        );


        const content =
            renderMarkdown(report.content);

        container.append(
            header,
            metadata,
            downloadButtons,
            content
        );

    } catch (error) {

        if (requestId !== savedReportRequestId) {
            return;
        }

        loading.textContent =
            error.message || "Unable to open saved report.";

        console.error("Report retrieval failed:", error);

    }

}

function initializeExampleTopics() {

    const buttons = document.querySelectorAll(
        ".example-topic"
    );

    buttons.forEach(button => {

        button.addEventListener("click", () => {

            if (isResearching) {
                return;
            }

            elements.researchTopic.value =
                button.dataset.topic;

            updateCharacterCount();

            clearError();

            elements.researchTopic.focus();

        });

    });

}


function resetResearch() {

    if (isResearching) {
        return;
    }

    currentResearch = null;

    elements.researchTopic.value = "";

    elements.reportResult.replaceChildren();

    elements.reportResult.hidden = true;

    elements.loadingState.hidden = true;

    elements.emptyState.hidden = false;

    clearError();

    updateCharacterCount();

    switchView("research");

    elements.researchTopic.focus();

}


function createCopyButton(reportContent) {

    const button = document.createElement("button");

    button.type = "button";

    button.className = "secondary-btn";

    button.textContent = "Copy Report";

    button.addEventListener("click", async () => {

        try {

            await navigator.clipboard.writeText(
                String(reportContent ?? "")
            );

            button.textContent = "Copied!";

        } catch (error) {

            button.textContent = "Copy failed";

            console.error("Clipboard error:", error);

        }

        setTimeout(() => {

            button.textContent = "Copy Report";

        }, 2000);

    });

    return button;

}




initialize();
