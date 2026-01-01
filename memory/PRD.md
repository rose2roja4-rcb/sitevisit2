# MANIFEST - Site Visit Management System
## Product Requirements Document

### Original Problem Statement
Build a production-ready AI-powered Site Visit Management Web Application called "MANIFEST" (tagline: "SEEING IS BELIEVING") for BBEST REALTY - a real estate marketing company with 1000+ users.

### Architecture
- **Frontend**: React 19 with Tailwind CSS, Shadcn/UI components
- **Backend**: FastAPI (Python) with async MongoDB (Motor)
- **Database**: MongoDB
- **Authentication**: Emergent-managed Google OAuth
- **AI Integration**: Emergent LLM Key (GPT-5.2 for team analysis, Gemini for document extraction)

### User Personas & Roles (13 Roles)
1. **BBEST CEO** - Full visibility, AI analysis access
2. **Marketing Head** - Full visibility, AI analysis access
3. **Federation President** - Approves RBO Head requests
4. **Site Management Dept Head** - Verifies/Approves final claims
5. **Finance & Accounts Head** - Views MIS, processes payments
6. **Finance & Accounts Executive** - Processes advance/claim payments
7. **RBO Head** - Approves advance requests from team
8. **RBO Deputy Head** - Creates requests, views RBO data
9. **RBU Owner** - Creates requests, manages RBU
10. **Additional Field Manager (AFM)** - Creates advance requests & claims
11. **Wealth Advisor** - Field agents, create requests/claims
12. **Project Site Manager** - Uploads site visit photos
13. **System Admin** - Full CRUD on all master data

### Core Requirements
- Multi-level approval workflow for advances (Draft → Submitted → Approved → Paid)
- Multi-level workflow for claims (Draft → Submitted → Verified → Approved → Paid)
- AI-powered document extraction from uploaded forms
- AI-powered team performance analysis
- Photo upload for site visit evidence
- MIS Dashboard with KPIs and charts

### What's Been Implemented ✅
**Date: January 2025**

**Backend (Modular Structure - Refactored)**:
```
/app/backend/
├── server.py          # Main entry point (clean, 100 lines)
├── config.py          # Environment configuration
├── database.py        # MongoDB connection
├── models/            # Pydantic models by domain
│   ├── enums.py       # UserRole, AdvanceStatus, ClaimStatus
│   ├── user.py        # User, GoogleAuthRequest, TokenResponse
│   ├── organization.py # Federation, RBO, RBU, ProjectSite
│   ├── advance_request.py
│   ├── final_claim.py
│   └── ai_analysis.py
├── routers/           # API route handlers
│   ├── auth.py        # Google OAuth
│   ├── users.py       # User CRUD
│   ├── organizations.py # Federation/RBO/RBU/ProjectSite
│   ├── advance_requests.py # Workflow endpoints
│   ├── final_claims.py # Workflow endpoints
│   ├── photos.py      # Photo upload
│   ├── ai.py          # AI features
│   └── dashboard.py   # Stats & charts
├── services/          # Business logic
│   ├── auth_service.py # JWT handling
│   └── ai_service.py  # LLM integrations
└── utils/             # Helpers
    └── helpers.py     # Reference number generation
```

- ✅ Google OAuth authentication with JWT tokens
- ✅ 13 user roles with RBAC middleware
- ✅ Federation/RBO/RBU/ProjectSite CRUD APIs
- ✅ Advance Request workflow APIs (create, submit, approve, reject, pay)
- ✅ Final Claim workflow APIs (create, submit, verify, approve, reject, pay)
- ✅ Photo upload with local storage
- ✅ AI document extraction endpoint (Gemini 2.5 Flash)
- ✅ AI team analysis endpoint (GPT-5.2)
- ✅ Dashboard stats and chart data APIs

**Frontend Pages**:
- ✅ LoginPage - Google OAuth with MANIFEST branding
- ✅ DashboardPage - KPIs, charts, quick actions
- ✅ AdvanceRequestsPage - Form, list, tabs, approval dialogs
- ✅ FinalClaimsPage - Multi-part form, list, verification dialogs
- ✅ UsersPage - Admin user management
- ✅ FederationsPage - Federation/RBO/RBU management
- ✅ ProjectSitesPage - Site management
- ✅ AIAnalysisPage - Team performance analysis with AI

**Design System**:
- ✅ Outfit font for headings, Public Sans for body
- ✅ Deep Navy (#0F172A), Safety Orange (#F97316), Paper White (#F8FAFC)
- ✅ Professional enterprise design

### Prioritized Backlog

**P0 - Critical (Done)**
- ✅ Authentication & Authorization
- ✅ Advance Request Workflow
- ✅ Final Claim Workflow
- ✅ Dashboard & KPIs

**P1 - Important (Ready)**
- ⬜ OCR form upload with AI extraction preview
- ⬜ PDF/Excel export for reports
- ⬜ Email notifications for workflow status changes

**P2 - Nice to Have**
- ⬜ Mobile app (React Native)
- ⬜ Offline mode for field agents
- ⬜ Advanced analytics with drill-down

### Next Tasks
1. Add OCR upload flow with preview/edit screen
2. Implement PDF export for advance requests and claims
3. Add email notifications using SendGrid/Resend
4. Add photo gallery view for claims
5. Implement advanced filters and date range selection for reports
