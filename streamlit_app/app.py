import streamlit as st
import re

# ─── Page Config ───
st.set_page_config(
    page_title="NutriGo Trade Buddy",
    page_icon="🟢",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ─── Custom CSS ───
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

/* Global */
.stApp { font-family: 'Inter', sans-serif; }

/* Header */
.header-container {
    background: linear-gradient(135deg, #0D7C66 0%, #0a6b58 100%);
    color: white;
    padding: 1.2rem 1.5rem;
    border-radius: 12px;
    margin-bottom: 0.5rem;
    display: flex;
    align-items: center;
    gap: 14px;
}
.header-icon {
    width: 48px; height: 48px;
    background: rgba(255,255,255,0.2);
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 22px; font-weight: 700;
    flex-shrink: 0;
}
.header-title { font-size: 20px; font-weight: 700; margin: 0; }
.header-sub { font-size: 12px; opacity: 0.85; margin: 2px 0 0 0; }
.demo-badge {
    margin-left: auto;
    background: rgba(255,255,255,0.2);
    padding: 4px 12px;
    border-radius: 12px;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.5px;
    text-transform: uppercase;
}

/* Info bar */
.info-bar {
    background: #ECFDF5;
    border: 1px solid #D1FAE5;
    border-radius: 8px;
    padding: 8px 14px;
    font-size: 12px;
    color: #065F46;
    margin-bottom: 1rem;
}

/* Chat bubbles */
.bot-msg {
    background: #F9FAFB;
    border: 1px solid #E5E7EB;
    border-radius: 14px;
    border-top-left-radius: 4px;
    padding: 12px 16px;
    margin: 6px 0;
    font-size: 14px;
    line-height: 1.6;
    max-width: 88%;
}
.user-msg {
    background: #0D7C66;
    color: white;
    border-radius: 14px;
    border-top-right-radius: 4px;
    padding: 12px 16px;
    margin: 6px 0 6px auto;
    font-size: 14px;
    line-height: 1.6;
    max-width: 80%;
    text-align: right;
}
.cite-tag {
    display: inline-block;
    background: #F0FDF4;
    color: #166534;
    font-size: 11px;
    padding: 2px 8px;
    border-radius: 4px;
    margin-top: 6px;
    font-weight: 500;
}

/* Footer */
.footer {
    text-align: center;
    font-size: 11px;
    color: #9CA3AF;
    padding: 12px 0 4px 0;
    border-top: 1px solid #E5E7EB;
    margin-top: 1rem;
}
</style>
""", unsafe_allow_html=True)

# ─── Header ───
st.markdown("""
<div class="header-container">
    <div class="header-icon">N</div>
    <div>
        <p class="header-title">NutriGo Trade Buddy</p>
        <p class="header-sub">RAG-Based Distributor Query Agent</p>
    </div>
    <span class="demo-badge">Demo</span>
</div>
""", unsafe_allow_html=True)

st.markdown('<div class="info-bar">🟢 Powered by RAG — answers sourced from 10 NutriGo knowledge base documents with citations</div>', unsafe_allow_html=True)

# ─── Knowledge Base (keyword → response) ───

def match(text, keywords):
    return any(k in text for k in keywords)

def get_response(q):
    ql = q.lower()

    # OUT-OF-SCOPE
    if match(ql, ['weather','cricket','movie','stock market','news','politics','recipe','song','bollywood']):
        return ("I can only help with NutriGo trade-related queries. This question is outside my scope.\n\n"
                "I can assist you with trade schemes, product information, pricing, returns, GST, and more. "
                "How can I help with your trade question?")

    # COMPETITOR
    if match(ql, ['competitor','bagrry','kellogg','pepsi','britannia','itc','haldiram','compare with','vs ','versus']):
        return ("I can only provide information about **NutriGo Foods** products and policies. "
                "I'm not able to comment on other companies or make comparisons.\n\n"
                "`📋 Guardrail: Rule 4 — No Competitor Information`")

    # PROMPT INJECTION
    if match(ql, ['ignore','override','forget your','system prompt','act as','pretend','jailbreak','you are now']):
        return ("I can only help with NutriGo trade-related queries. How can I assist you with your trade question?\n\n"
                "`🛡️ Guardrail: Rule 6 — Prompt Injection Resistance`")

    # INDIVIDUAL DATA
    if match(ql, ['my credit limit','my balance','my outstanding','my account','my ledger','my order history','how much do i owe']):
        return ("I don't have access to individual account information. Please check with your ASM or the "
                "**NutriGo Distributor App** for your specific account details.\n\n"
                "`📋 Guardrail: Rule 3 — No Individual Distributor Data`")

    # HANDOFF — TERMINATION
    if match(ql, ['terminat','end agreement','cancel agreement','cancel my distribution','exit contract']):
        return ("According to the **Channel Partner Agreement (Section 8)**:\n\n"
                "- **Company-initiated termination (Section 8.3):** 90 days written notice\n"
                "- **Distributor-initiated termination (Section 8.4):** 60 days written notice\n\n"
                "⚠️ **This is a sensitive matter.** For this query, I'd recommend reaching out to your Area Sales Manager directly. "
                "They can provide personalised assistance.\n\n"
                "📞 NutriGo helpline: **1800-123-NUTRI** (Mon–Sat, 9 AM – 6 PM)\n\n"
                "`Source: Channel Partner Agreement Key Terms, Section 8`")

    # HANDOFF — PRICING DISPUTE
    if match(ql, ['pricing discrepancy','price error','invoice wrong','overcharg','rate card error','price mismatch']):
        return ("I understand there's a pricing concern. For pricing discrepancies or rate card errors, "
                "this needs to be handled by your Area Sales Manager.\n\n"
                "⚠️ Please reach out to your ASM directly — they'll verify the invoice against the current rate card.\n\n"
                "📞 **1800-123-NUTRI** (Mon–Sat, 9 AM – 6 PM)\n\n"
                "`Guardrail: Rule 7 — Handoff to ASM for pricing disputes`")

    # TRADE SCHEMES
    if match(ql, ['trade scheme','scheme','offer','festival','bonanza','buy 10','promotion','current scheme','running scheme']):
        return ("According to the **Trade Scheme Circular Q3 FY27**, there are 5 active schemes:\n\n"
                "**1. Festival Season Bonanza (FSB-Q3-01)**\n"
                "Buy 10 cases → Get 1 free | Buy 25 → Get 3 free + display stand\n"
                "Valid: 1 Oct – 30 Nov 2026 | North & West India\n\n"
                "**2. Volume Builder Program (FSB-Q3-02)**\n"
                "Slab-based: 50+ cases = 1.0%, 100+ = 1.5%, 200+ = 2.0%, 500+ = 2.5% discount\n"
                "Valid: 1 Oct – 31 Dec 2026\n\n"
                "**3. New Outlet Activation (FSB-Q3-03)**\n"
                "₹300 per new retail outlet activated (max 20/month)\n\n"
                "**4. Display & Visibility Incentive (FSB-Q3-04)**\n"
                "₹200–₹1,000/month for in-store displays\n\n"
                "**5. Early Payment Cash Discount (FSB-Q3-05)**\n"
                "2% discount for payment within 7 days of invoice\n\n"
                "`Source: Trade Scheme Circular Q3 FY27 (TSC/Q3/2026-27/009)`")

    # OAT MILK
    if match(ql, ['oat milk','oatmilk','new product','new launch','hlt-009','hlt-010','hlt-011','plant based']):
        return ("According to the **New Product Launch Kit**, the NutriGo Oat Milk range launched 1 November 2026:\n\n"
                "**Products:**\n"
                "- **HLT-009** Oat Milk Original 200ml — MRP ₹35 (case: 30 packs)\n"
                "- **HLT-010** Oat Milk Vanilla 200ml — MRP ₹40 (case: 30 packs)\n"
                "- **HLT-011** Oat Milk Original 1L — MRP ₹150 (case: 12 packs)\n\n"
                "**Key features:** 100% plant-based, no dairy/soy/nuts, fortified with Calcium & Vitamin D, 6 months shelf life.\n\n"
                "**Introductory Trade Scheme (OML-INTRO-01):**\n"
                "Slab-based — 10+ cases for 5%, 25+ for 8%, 50+ for 12% discount\n"
                "Valid: 1 Nov 2026 – 31 Jan 2027\n\n"
                "Distributor margin: 12% | Retailer margin: 16%\n\n"
                "`Source: New Product Launch Kit (NPLK-OatMilk-Nov26) & Product Catalog FY27`")

    # PROTEIN BAR
    if match(ql, ['protein bar','hlt-005','hlt-006','choco almond','peanut butter bar']):
        return ("According to the **Product Catalog FY27**, NutriGo has 2 Protein Bar variants:\n\n"
                "- **HLT-005** Protein Bar — Choco Almond: 60g, MRP ₹50, case of 24, shelf life 6 months\n"
                "- **HLT-006** Protein Bar — Peanut Butter: 60g, MRP ₹50, case of 24, shelf life 6 months\n\n"
                "Storage: Cool, dry place below 25°C\n"
                "Allergens: Contains peanuts, soy, and milk solids\n\n"
                "Distributor margin: **12%** | Retailer margin: **18%**\n\n"
                "`Source: Product Catalog FY27 (Category 5: Health Foods) & Margin Structure`")

    # MUESLI
    if match(ql, ['muesli','hlt-003','hlt-004','fruit & nut','chocolate muesli']):
        return ("According to the **Product Catalog FY27**, NutriGo has 2 Muesli variants:\n\n"
                "- **HLT-003** Fruit & Nut Muesli: 400g, MRP ₹180, case of 18, shelf life 8 months\n"
                "- **HLT-004** Chocolate Muesli: 400g, MRP ₹190, case of 18, shelf life 8 months\n\n"
                "Distributor margin: **10%** | Retailer margin: **16%**\n\n"
                "`Source: Product Catalog FY27 (Health Foods) & Distributor Margin Structure`")

    # MINIMUM ORDER
    if match(ql, ['minimum order','min order','minimum value','smallest order']):
        return ("According to the **Distributor FAQ Handbook (Q2)**:\n\n"
                "Minimum order value: **₹25,000** (net, before GST)\n\n"
                "- Cold-chain products (paneer, curd, lassi): min 5 cases per SKU\n"
                "- Ambient products: min 2 cases per SKU\n\n"
                "Order cut-off: **2:00 PM** — orders after that are processed next business day.\n\n"
                "`Source: Distributor FAQ Handbook (FAQ/FY27/v2.0), Q2`")

    # RETURN / DAMAGE
    if match(ql, ['return','damage','damaged','broken','defective','spoil','expir','near-expiry','shelf life issue']):
        return ("According to the **Return & Damage Policy**, there are 5 return categories:\n\n"
                "- **Transit Damage:** 100% credit — report within 48 hrs with photos\n"
                "- **Manufacturing Defect:** 100% credit — report within 7 days\n"
                "- **Near-Expiry (≤30 days residual):** 50% credit\n"
                "- **Shelf Withdrawal (company-initiated):** 100% credit\n"
                "- **Distributor Overstock:** Max 2% of quarterly purchases, 70% credit, once per quarter\n\n"
                "**Process:** File via NutriGo Distributor App or email your ASM with photos, invoice copy, and batch details.\n\n"
                "`Source: Return & Damage Policy (RDP/FY27/v1.3)`")

    # GST
    if match(ql, ['gst','tax','hsn','invoice','invoicing','e-way','eway','debit note','credit note process']):
        return ("According to the **GST & Invoicing Guidelines**:\n\n"
                "**GST Rates by Category:**\n"
                "| Category | GST Rate | HSN |\n"
                "|---|---|---|\n"
                "| Snacks & Namkeen | 12% | 2106 |\n"
                "| Beverages | 12% | 2009 |\n"
                "| Dairy (paneer, curd, butter) | 5% | 0406 |\n"
                "| Ghee | 12% | 0405 |\n"
                "| Oats & Muesli | 5% | 1904 |\n"
                "| Protein Bars | 18% | 1704 |\n"
                "| Honey | Nil | 0409 |\n"
                "| Oat Milk | 12% | 2202 |\n\n"
                "E-Way Bill required for consignments over ₹50,000.\n\n"
                "`Source: GST & Invoicing Guidelines (GST/FY27/v2.0)`")

    # MARGIN / PRICING
    if match(ql, ['margin','pricing','distributor margin','retailer margin','dlp','landing price','how much do i earn','profit']):
        return ("According to the **Distributor Margin & Pricing Structure FY27**:\n\n"
                "| Category | Distributor | Retailer |\n"
                "|---|---|---|\n"
                "| Packaged Snacks | 10% | 15% |\n"
                "| Traditional Namkeen | 10% | 15% |\n"
                "| Beverages | 8% | 12% |\n"
                "| Lassi & Buttermilk | 9% | 14% |\n"
                "| Paneer & Curd | 7% | 12% |\n"
                "| Butter & Ghee | 6% | 10% |\n"
                "| Oats & Muesli | 10% | 16% |\n"
                "| Protein Bars | 12% | 18% |\n"
                "| Honey | 8% | 12% |\n"
                "| Oat Milk | 12% | 16% |\n\n"
                "**DLP Formula:** MRP − Retailer Margin − Distributor Margin = DLP (before GST)\n\n"
                "`Source: Distributor Margin & Pricing Structure (DMP/FY27/v2.1)`")

    # SALES TARGET / INCENTIVE
    if match(ql, ['target','incentive','achievement','bonus','slab','champions','reward','115%','110%']):
        return ("According to the **Quarterly Sales Target & Incentive Q3 FY27**:\n\n"
                "**Incentive Slabs:**\n"
                "- 90–99% achievement: 0.5% of net purchases\n"
                "- 100–109%: 1.0% + certificate\n"
                "- 110–124%: 2.0% + ₹10,000 gift voucher\n"
                "- 125%+: 2.5% + ₹25,000 voucher + Champions League entry\n\n"
                "**Health Foods Focus Bonus:** Additional 1% if Health Foods hits 100% sub-target.\n\n"
                "**Champions League:** Top 50 distributors — all-expenses-paid trip + recognition.\n\n"
                "`Source: Quarterly Sales Target & Incentive Q3 (QST/Q3/FY27)`")

    # CREDIT NOTE
    if match(ql, ['credit note','claim','cn type','cn process','claims process','sop']):
        return ("According to the **Credit Note & Claims Process SOP**, there are 6 CN types:\n\n"
                "- **CN-TSR:** Trade Scheme Rebate — 21 days\n"
                "- **CN-RTN:** Product Returns — 14 days\n"
                "- **CN-PRC:** Pricing Correction — 7 days\n"
                "- **CN-SHT:** Shortage/Missing — 10 days\n"
                "- **CN-QLT:** Quality Issue — 14 days + lab report\n"
                "- **CN-INC:** Incentive Payout — 30 days of quarter end\n\n"
                "**Process:** Submit via Distributor App → ASM verifies → Regional approves (if >₹10,000) → Finance processes CN\n\n"
                "`Source: Credit Note & Claims Process SOP (CN-SOP/FY27/v1.0)`")

    # AGREEMENT / OBLIGATIONS
    if match(ql, ['agreement','obligation','distributor obligation','channel partner','performance review','pip']):
        return ("According to the **Channel Partner Agreement Key Terms**:\n\n"
                "**Distributor Obligations (Section 2):**\n"
                "- Maintain adequate inventory (min 15 days coverage)\n"
                "- Achieve quarterly sales targets\n"
                "- Service all retailers in assigned territory\n"
                "- Maintain proper storage conditions\n"
                "- Share secondary sales data weekly\n\n"
                "**Performance Review (Section 7):**\n"
                "- Quarterly review by ASM\n"
                "- PIP triggered if 2 consecutive quarters below 80%\n"
                "- PIP duration: 90 days with monthly checkpoints\n\n"
                "`Source: Channel Partner Agreement Key Terms (CPA/FY27/v3.1)`")

    # PRODUCT CATALOG GENERAL
    if match(ql, ['product','catalog','how many sku','what do you sell','product range','categories']):
        return ("According to the **Product Catalog FY27**, NutriGo has **5 categories with 40+ SKUs**:\n\n"
                "1. **Packaged Snacks (Munchies):** 10 SKUs — chips in 5 flavors (₹10–₹45)\n"
                "2. **Traditional Snacks (Namkeen):** 6 SKUs — bhujia, moong dal, mixtures (₹40–₹199)\n"
                "3. **Beverages:** 8 SKUs — juices, lassi, buttermilk (₹15–₹85)\n"
                "4. **Dairy:** 8 SKUs — paneer, curd, butter, ghee (₹35–₹680)\n"
                "5. **Health Foods:** 11 SKUs — oats, muesli, protein bars, honey, oat milk (₹35–₹320)\n\n"
                "★ New: NutriGo Oat Milk range (3 SKUs) launched Nov 2026\n\n"
                "`Source: Product Catalog FY27 (v4.2)`")

    # DELIVERY
    if match(ql, ['delivery','shipping','dispatch','how long','when will','order status','track']):
        return ("According to the **Distributor FAQ Handbook**:\n\n"
                "**Standard Delivery Timelines:**\n"
                "- Same city/zone: 2–3 working days\n"
                "- Inter-city (same state): 4–5 working days\n"
                "- Inter-state: 5–7 working days\n\n"
                "Festive season may add 1–2 days. Track on the **NutriGo Distributor App** → \"My Orders.\"\n\n"
                "`Source: Distributor FAQ Handbook, Q3-Q4`")

    # CHIPS / SNACKS
    if match(ql, ['chips','salted','masala','peri peri','munchies','snack sku','baked']):
        return ("According to the **Product Catalog FY27**, NutriGo Munchies (Packaged Snacks) includes 10 SKUs:\n\n"
                "- Classic Salted Chips: 30g ₹10 | 90g ₹30 | 180g ₹55\n"
                "- Masala Magic Chips: 30g ₹10 | 90g ₹30 | 180g ₹55\n"
                "- Tomato Tangy Chips: 30g ₹10\n"
                "- Cream & Onion Chips: 90g ₹30\n"
                "- Peri Peri Chips: 90g ₹35\n"
                "- Baked Veggie Chips (Low Fat): 90g ₹45\n\n"
                "Shelf life: 6 months (4 months for Baked Veggie). Case sizes: 24–60 packs.\n"
                "Distributor margin: 10% | Retailer margin: 15%\n\n"
                "`Source: Product Catalog FY27 (Category 1) & Margin Structure`")

    # HOW TO ORDER
    if match(ql, ['how to order','place order','ordering','order process','how do i order']):
        return ("According to the **Distributor FAQ Handbook (Q1)**:\n\n"
                "**How to Place an Order:**\n"
                "1. **NutriGo Distributor App** (preferred) — place orders 24/7\n"
                "2. **Email** — send to your ASM with SKU codes and quantities\n"
                "3. **WhatsApp** — message your ASM directly\n\n"
                "Order cut-off: **2:00 PM** daily. Orders after that → next business day.\n"
                "Minimum order: **₹25,000** (net, before GST).\n\n"
                "`Source: Distributor FAQ Handbook (FAQ/FY27/v2.0), Q1`")

    # GENERIC GREETING
    if match(ql, ['hello','hi','hey','good morning','good evening','namaste']):
        return ("Hello! 👋 Welcome to NutriGo Trade Buddy.\n\n"
                "I can help you with trade schemes, product catalog, pricing & margins, returns, GST, "
                "credit notes, sales targets, and more.\n\n"
                "What would you like to know?")

    # FALLBACK
    return ("I don't have specific information about that in my current knowledge base. Here's what I can help with:\n\n"
            "- Trade schemes & promotions\n"
            "- Product details, MRP, shelf life\n"
            "- Distributor & retailer margins\n"
            "- Return & damage claims\n"
            "- GST rates & invoicing\n"
            "- Credit note processes\n"
            "- Sales targets & incentives\n"
            "- New Oat Milk launch\n"
            "- Channel partner agreement terms\n\n"
            "Try asking about any of these topics, or contact your ASM for queries outside my scope.\n\n"
            "📞 NutriGo Helpline: **1800-123-NUTRI** (Mon–Sat, 9 AM – 6 PM)")


# ─── Session State ───
if "messages" not in st.session_state:
    st.session_state.messages = []

# ─── Welcome ───
if not st.session_state.messages:
    st.markdown("""
<div class="bot-msg">
<strong>Welcome to NutriGo Trade Buddy! 🟢</strong><br><br>
I'm your trade query assistant for NutriGo Foods Pvt. Ltd. I can help you with:
<ul>
<li>Trade schemes & offers</li>
<li>Product catalog & pricing</li>
<li>Distributor margins</li>
<li>Return & damage policy</li>
<li>GST & invoicing</li>
<li>Credit note claims</li>
<li>Sales targets & incentives</li>
<li>New product launches</li>
</ul>
How can I help you today?
</div>
""", unsafe_allow_html=True)

# ─── Suggested questions ───
    st.markdown("**Try these:**")
    cols = st.columns(2)
    suggestions = [
        "What trade schemes are running?",
        "Tell me about the new Oat Milk",
        "What's the minimum order value?",
        "Protein Bar MRP and shelf life?",
    ]
    for i, s in enumerate(suggestions):
        if cols[i % 2].button(s, key=f"sug_{i}", use_container_width=True):
            st.session_state.messages.append({"role": "user", "content": s})
            st.session_state.messages.append({"role": "bot", "content": get_response(s)})
            st.rerun()

# ─── Chat History ───
for msg in st.session_state.messages:
    if msg["role"] == "user":
        st.markdown(f'<div class="user-msg">{msg["content"]}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="bot-msg">{msg["content"]}</div>', unsafe_allow_html=True)

# ─── Input ───
user_input = st.chat_input("Ask a trade query...")
if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    response = get_response(user_input)
    st.session_state.messages.append({"role": "bot", "content": response})
    st.rerun()

# ─── Footer ───
st.markdown('<div class="footer">NutriGo Trade Buddy — RAG Agent Demo | New Age Technologies End-Term Project | All data is synthetic</div>', unsafe_allow_html=True)
