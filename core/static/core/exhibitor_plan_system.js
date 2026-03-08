(function () {
    const STATE = {
        selectedPlan: null,
        productCount: 0,
        sortAsc: false,
        leads: [
            { name: "Aung Min", phone: "09-220011", service: "Solar Installation", date: "2026-02-14", status: "New" },
            { name: "Thiri Co", phone: "09-220012", service: "Battery Systems", date: "2026-02-12", status: "Contacted" },
            { name: "Shine Group", phone: "09-220013", service: "Maintenance", date: "2026-02-16", status: "Closed" },
            { name: "Moe Solar", phone: "09-220014", service: "Consultancy", date: "2026-02-15", status: "New" },
        ],
        chats: [
            { id: 1, name: "Aung Min", messages: [{ me: false, text: "Need quotation for 20kW." }, { me: true, text: "Sure, sending details now." }] },
            { id: 2, name: "Thiri Co", messages: [{ me: false, text: "Do you support Mandalay?" }] },
            { id: 3, name: "Moe Solar", messages: [{ me: false, text: "Can we schedule a call?" }] },
        ],
        activeChatId: 1,
    };

    const PLAN_SCHEMA = {
        basic: {
            name: "Basic",
            duration: "1 Month",
            productLimit: 5,
            tags: [],
            features: [
                "Digital Booth Page",
                "Product/Service",
                "Inquiry Form",
                "Direct Message",
            ],
        },
        standard: {
            name: "Standard",
            duration: "3 Months",
            productLimit: 15,
            tags: [],
            features: [
                "Basic Features",
                "Gallery Upload",
                "Video Upload (1)",
                "Direct Message Toggle",
            ],
        },
        premium: {
            name: "Premium",
            duration: "6 Months",
            productLimit: 30,
            tags: ["Most Popular"],
            features: [
                "Standard Features",
                "Video Upload (3)",
                "Featured Badge",
                "Analytics Toggle",
            ],
        },
        platinum: {
            name: "Platinum",
            duration: "12 Months",
            productLimit: Number.MAX_SAFE_INTEGER,
            tags: ["Best Value"],
            features: [
                "Unlimited Products",
                "Video Upload (10)",
                "Homepage Banner",
                "Custom Landing Title",
                "Priority Lead Routing",
                "Dedicated Manager",
            ],
        },
    };

    const FILE_LIMIT = 5 * 1024 * 1024;
    const panels = {
        plan: document.getElementById("planSelectionPanel"),
        registration: document.getElementById("registrationPanel"),
        dashboard: document.getElementById("dashboardPanel"),
        messages: document.getElementById("messagesPanel"),
    };

    function showPanel(name) {
        Object.values(panels).forEach((p) => p.classList.remove("active"));
        panels[name].classList.add("active");
    }

    function toast(msg) {
        const t = document.getElementById("toast");
        t.textContent = msg;
        t.classList.add("show");
        setTimeout(() => t.classList.remove("show"), 2200);
    }

    function renderPlanTable() {
        const grid = document.getElementById("planGrid");
        grid.innerHTML = Object.entries(PLAN_SCHEMA).map(([key, plan]) => {
            const tags = plan.tags.map((t) => `<span class="tag">${t}</span>`).join("");
            const features = plan.features.map((f) => `<li>${f}</li>`).join("");
            return `<div class="plan-card">
                <div class="plan-card-head">
                    <div class="plan-card-title">${plan.name}${tags}</div>
                    <div class="plan-card-duration">${plan.duration}</div>
                </div>
                <div class="plan-card-features">
                    <ul>${features}</ul>
                </div>
                <div class="plan-card-actions">
                    <button class="btn-primary select-plan-btn" data-plan="${key}">Select Plan</button>
                </div>
            </div>`;
        }).join("");
        document.querySelectorAll(".select-plan-btn").forEach((btn) => {
            btn.addEventListener("click", () => {
                STATE.selectedPlan = btn.dataset.plan;
                document.getElementById("selectedPlanLabel").textContent = PLAN_SCHEMA[STATE.selectedPlan].name;
                document.getElementById("productLimitLabel").textContent =
                    `Max products: ${PLAN_SCHEMA[STATE.selectedPlan].productLimit === Number.MAX_SAFE_INTEGER ? "Unlimited" : PLAN_SCHEMA[STATE.selectedPlan].productLimit}`;
                renderConditionalFields();
                resetProducts();
                history.replaceState(null, "", `?step=register&plan=${STATE.selectedPlan}`);
                showPanel("registration");
            });
        });
    }

    function renderConditionalFields() {
        const target = document.getElementById("planConditionalFields");
        const p = STATE.selectedPlan;
        const fields = [];
        if (p === "standard" || p === "premium" || p === "platinum") {
            fields.push(`<div class="field"><label>Gallery Upload</label><input type="file" name="gallery" multiple accept="image/*"></div>`);
        }
        if (p === "standard") {
            fields.push(`<div class="field"><label><input type="checkbox" name="enableDM" checked> Enable Direct Message</label></div>`);
        }
        if (p === "premium") {
            fields.push(`<div class="field"><label>Video Upload</label><input type="file" name="video" accept="video/*"></div>`);
            fields.push(`<div class="field"><label><input type="checkbox" name="featuredBadge"> Featured Badge</label></div>`);
            fields.push(`<div class="field"><label><input type="checkbox" name="analyticsEnable"> Analytics Enable</label></div>`);
        }
        if (p === "platinum") {
            fields.push(`<div class="field"><label>Homepage Banner Upload</label><input type="file" name="homepageBanner" accept="image/*"></div>`);
            fields.push(`<div class="field"><label>Custom Landing Page Title</label><input type="text" name="landingTitle"></div>`);
            fields.push(`<div class="field"><label><input type="checkbox" name="priorityLead"> Priority Lead Routing</label></div>`);
            fields.push(`<div class="field"><label>Dedicated Manager Note</label><textarea name="managerNote" rows="2"></textarea></div>`);
        }
        target.innerHTML = fields.join("");
    }

    function resetProducts() {
        STATE.productCount = 0;
        document.getElementById("productsContainer").innerHTML = "";
        addProduct();
    }

    function addProduct() {
        const limit = PLAN_SCHEMA[STATE.selectedPlan].productLimit;
        if (STATE.productCount >= limit) {
            document.getElementById("productGlobalError").textContent = "Product limit reached for this plan.";
            return;
        }
        document.getElementById("productGlobalError").textContent = "";
        STATE.productCount += 1;
        const c = document.getElementById("productsContainer");
        const idx = STATE.productCount;
        const block = document.createElement("div");
        block.className = "product-card";
        block.innerHTML = `
            <div class="grid-2">
                <div class="field"><label>Product Name *</label><input type="text" name="productName_${idx}" required><small class="error-msg"></small></div>
                <div class="field"><label>Product Image Upload</label><input type="file" name="productImage_${idx}" accept="image/*"><small class="error-msg"></small></div>
            </div>
            <div class="field"><label>Short Description</label><textarea name="productDesc_${idx}" rows="2"></textarea></div>
        `;
        c.appendChild(block);
    }

    function validateForm() {
        let ok = true;
        document.querySelectorAll(".error-msg").forEach((e) => (e.textContent = ""));
        document.querySelectorAll(".error").forEach((el) => el.classList.remove("error"));

        const form = document.getElementById("boothForm");
        const company = form.querySelector('[name="companyName"]');
        if (!company.value.trim()) {
            ok = false;
            company.classList.add("error");
            company.parentElement.querySelector(".error-msg").textContent = "Company name is required.";
        }

        const allFiles = form.querySelectorAll('input[type="file"]');
        allFiles.forEach((f) => {
            Array.from(f.files || []).forEach((file) => {
                if (file.size > FILE_LIMIT) {
                    ok = false;
                    f.classList.add("error");
                    const msg = f.parentElement.querySelector(".error-msg");
                    if (msg) msg.textContent = "File size must be under 5MB.";
                }
            });
        });

        const limit = PLAN_SCHEMA[STATE.selectedPlan].productLimit;
        const productBlocks = form.querySelectorAll(".product-card");
        if (productBlocks.length > limit) {
            ok = false;
            document.getElementById("productGlobalError").textContent = "Product limit exceeded.";
        }
        productBlocks.forEach((b) => {
            const required = b.querySelector('input[required]');
            if (required && !required.value.trim()) {
                ok = false;
                required.classList.add("error");
                b.querySelector(".error-msg").textContent = "Product name is required.";
            }
        });

        return ok;
    }

    function buildBoothPreview() {
        const f = new FormData(document.getElementById("boothForm"));
        const company = f.get("companyName") || "-";
        const desc = f.get("description") || "-";
        const plan = PLAN_SCHEMA[STATE.selectedPlan].name;
        const upgradeBtn = document.getElementById("upgradePlanBtn");
        upgradeBtn.style.display = STATE.selectedPlan === "platinum" ? "none" : "inline-flex";
        document.getElementById("boothPreview").innerHTML = `
            <strong>${company}</strong><br>
            <span class="status-pill">${plan}</span>
            <p style="margin:8px 0 0;color:#a078f8;">${desc}</p>
        `;
    }

    function renderLeads() {
        const filter = document.getElementById("statusFilter").value;
        let rows = [...STATE.leads];
        rows.sort((a, b) => STATE.sortAsc ? a.date.localeCompare(b.date) : b.date.localeCompare(a.date));
        if (filter !== "all") rows = rows.filter((r) => r.status === filter);
        const body = document.getElementById("leadsTableBody");
        body.innerHTML = rows.map((r) => `
            <tr>
                <td>${r.name}</td>
                <td>${r.phone}</td>
                <td>${r.service}</td>
                <td>${r.date}</td>
                <td><span class="status-pill">${r.status}</span></td>
                <td><button class="btn-outline btn-sm">View</button></td>
            </tr>`).join("");
    }

    function renderChats() {
        const chatList = document.getElementById("chatList");
        chatList.innerHTML = STATE.chats.map((c) => `
            <div class="chat-item ${c.id === STATE.activeChatId ? "active" : ""}" data-id="${c.id}">
                <strong>${c.name}</strong><br><small>${c.messages[c.messages.length - 1].text}</small>
            </div>`).join("");
        chatList.querySelectorAll(".chat-item").forEach((i) => {
            i.addEventListener("click", () => {
                STATE.activeChatId = Number(i.dataset.id);
                renderChats();
                renderChatDetail();
            });
        });
    }

    function renderChatDetail() {
        const chat = STATE.chats.find((c) => c.id === STATE.activeChatId);
        document.getElementById("chatHeader").textContent = chat.name;
        document.getElementById("chatBody").innerHTML = chat.messages.map((m) =>
            `<div class="bubble ${m.me ? "me" : ""}">${m.text}</div>`
        ).join("");
    }

    function bindEvents() {
        document.getElementById("addProductBtn").addEventListener("click", addProduct);
        document.getElementById("boothForm").addEventListener("submit", (e) => {
            e.preventDefault();
            if (!validateForm()) return;
            buildBoothPreview();
            toast("Booth created successfully.");
            showPanel("dashboard");
            renderLeads();
        });
        document.getElementById("statusFilter").addEventListener("change", renderLeads);
        document.getElementById("sortDateBtn").addEventListener("click", () => {
            STATE.sortAsc = !STATE.sortAsc;
            renderLeads();
        });
        document.getElementById("openDashboardBtn").addEventListener("click", () => showPanel("dashboard"));
        document.getElementById("openMessagesBtn").addEventListener("click", () => {
            showPanel("messages");
            renderChats();
            renderChatDetail();
        });
        document.getElementById("sendChatBtn").addEventListener("click", () => {
            const input = document.getElementById("chatInput");
            if (!input.value.trim()) return;
            const chat = STATE.chats.find((c) => c.id === STATE.activeChatId);
            chat.messages.push({ me: true, text: input.value.trim() });
            input.value = "";
            renderChats();
            renderChatDetail();
        });
        document.getElementById("upgradePlanBtn").addEventListener("click", openUpgradeModal);
        document.getElementById("closeUpgradeModalBtn").addEventListener("click", closeUpgradeModal);
        document.getElementById("confirmUpgradeBtn").addEventListener("click", () => {
            closeUpgradeModal();
            toast("Upgrade request confirmed.");
        });
    }

    function openUpgradeModal() {
        const current = STATE.selectedPlan || "basic";
        const target = current === "platinum" ? "platinum" : (current === "premium" ? "platinum" : "premium");
        const benefits = {
            premium: ["More products", "Video upload", "Featured badge", "Analytics"],
            platinum: ["Unlimited products", "Top sponsored slot", "Homepage banner", "Dedicated manager"],
        }[target];
        document.getElementById("upgradeBenefits").innerHTML = benefits.map((b) => `<li>${b}</li>`).join("");
        document.getElementById("upgradeModal").classList.add("active");
    }

    function closeUpgradeModal() {
        document.getElementById("upgradeModal").classList.remove("active");
    }

    document.addEventListener("DOMContentLoaded", () => {
        renderPlanTable();
        bindEvents();
    });
})();
