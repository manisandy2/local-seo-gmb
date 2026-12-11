# LocalSEO AI — Frontend

React-based frontend for the LocalSEO AI multi-tenant SaaS platform.

The frontend provides the dashboard shell, navigation, module routes, and shared API services. Authentication API functions are integrated with the backend. Most business modules are currently placeholder pages and will be implemented in upcoming development phases.

## Technology Stack

| Technology | Version |
|---|---|
| React | 19.3.1 |
| React DOM | 19.3.1 |
| Vite | 8.4.0 |
| Tailwind CSS | 4.3.5 |
| React Router DOM | 7.18.7 |
| Lucide React | 1.89.0 |
| Oxlint | 1.94.0 |

## Prerequisites

- Node.js and npm
- LocalSEO AI backend environment
- PostgreSQL and Redis services for backend functionality

## Installation

```bash
cd frontend
npm install
Development
npm run dev


Vite displays the local development URL in the terminal.
Available Scripts
Command	Description
npm run dev	Start the development server
npm run build	Create a production build
npm run lint	Run Oxlint
npm run preview	Preview the production build

Production Build
npm run build


The production output is generated in the dist/ directory.
Lint
npm run lint


Project Structure
frontend/
├── src/
│   ├── assets/
│   ├── components/
│   │   ├── dashboard/
│   │   └── navigation/
│   ├── layouts/
│   ├── pages/
│   ├── routes/
│   ├── services/
│   ├── App.css
│   ├── App.jsx
│   ├── index.css
│   └── main.jsx
├── package.json
└── vite.config.js



## API Integration

The shared API client is located at:

`src/services/api.js`

API base path:

`/api/v1`

The API client supports:

- HTTP requests using the Fetch API
- JSON request and response handling
- Cookie credentials using `credentials: include`
- FormData request support
- Standardized API error handling
- Network error handling
- HTTP 204 response handling

The development server or deployment infrastructure must route `/api/v1`
requests to the backend API.

## Authentication API

Authentication service functions are located at:

`src/services/auth.js`

Available API operations:

| Operation | Method | Endpoint |
|---|---|---|
| Registration | POST | `/api/v1/auth/register` |
| Login | POST | `/api/v1/auth/login` |
| Refresh access token | POST | `/api/v1/auth/refresh` |
| Logout | POST | `/api/v1/auth/logout` |

These service functions connect to the backend authentication endpoints.
The frontend authentication user interface and protected-route workflow
should be documented separately when implemented.

## Current Implementation Status

### Implemented

- React and Vite application foundation
- Dashboard layout
- Sidebar and top navigation
- Dashboard components
- React Router configuration
- Shared API request service
- API error handling
- Authentication API service functions

### Planned / In Progress

- Complete registration and login interface
- Frontend authentication state management
- Protected routes
- Organization and membership management UI
- Google Business Profile integration
- Business location management
- Reviews and Google Posts management
- Local SEO audit and rank tracking
- Analytics and reporting
- AI content generation
- Automation workflows

## Development Notes

- Dashboard figures are illustrative demo data.
- Business module routes currently render placeholder pages.
- Backend authentication endpoints and frontend authentication API
  functions are available.
- Google Business Profile integration is planned for Phase 4.
- Public publishing and consequential profile changes will require
  explicit user approval.
