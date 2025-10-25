# VOK LeadGen FrontendThis is a [Next.js](https://nextjs.org) project bootstrapped with [`create-next-app`](https://nextjs.org/docs/app/api-reference/cli/create-next-app).



Modern Next.js 14 frontend for the VOK LeadGen platform with Shadcn UI, TypeScript, and Tailwind CSS.## Getting Started



## 🚀 Quick StartFirst, run the development server:



```bash```bash

cd frontend/frontendnpm run dev

npm install# or

npm run devyarn dev

```# or

pnpm dev

Frontend runs on **http://localhost:3000**  # or

Backend should run on **http://localhost:8000**bun dev

```

## ✅ What's Been Built

Open [http://localhost:3000](http://localhost:3000) with your browser to see the result.

### Core Infrastructure

- ✅ Next.js 14 with App RouterYou can start editing the page by modifying `app/page.tsx`. The page auto-updates as you edit the file.

- ✅ TypeScript + Tailwind CSS

- ✅ Shadcn UI (16 components installed)This project uses [`next/font`](https://nextjs.org/docs/app/building-your-application/optimizing/fonts) to automatically optimize and load [Geist](https://vercel.com/font), a new font family for Vercel.

- ✅ React Query + Zustand state management

- ✅ Full type-safe API client for all 36 backend endpoints## Learn More

- ✅ JWT authentication system

To learn more about Next.js, take a look at the following resources:

### Pages Completed

- ✅ **Login Page** (`/login`) - Form with validation- [Next.js Documentation](https://nextjs.org/docs) - learn about Next.js features and API.

- ✅ **Register Page** (`/register`) - User registration- [Learn Next.js](https://nextjs.org/learn) - an interactive Next.js tutorial.

- ✅ **Homepage** (`/`) - Auto-redirects to dashboard or login

You can check out [the Next.js GitHub repository](https://github.com/vercel/next.js) - your feedback and contributions are welcome!

### API Integration

Complete type-safe API clients for:## Deploy on Vercel

- Authentication (login, register, get user)

- Leads CRUD + bulk operations + import/exportThe easiest way to deploy your Next.js app is to use the [Vercel Platform](https://vercel.com/new?utm_medium=default-template&filter=next.js&utm_source=create-next-app&utm_campaign=create-next-app-readme) from the creators of Next.js.

- Scraping (LinkedIn, Google Maps, Instagram)

- Email Enrichment (Hunter.io, Snov.io)Check out our [Next.js deployment documentation](https://nextjs.org/docs/app/building-your-application/deploying) for more details.

- User management

## ⏳ What's Left to Build

### Pages to Complete
1. **Dashboard** (`/dashboard`) - Stats cards, charts, recent activity
2. **Leads Management** (`/leads`) - Data table, CRUD dialogs, filters
3. **Scraping Interface** (`/scraping`) - Job creation, queue, results
4. **Email Enrichment** (`/enrichment`) - Bulk enrichment, verification
5. **Settings** (`/settings`) - Profile, API keys, team management

### Components Needed
- Sidebar navigation
- Header with user menu
- Protected route wrapper
- Loading states
- Error boundaries

## 📦 Installed Dependencies

- `next@16.0.0`, `react@19.0.0`
- `@tanstack/react-query@5.67.2` - Server state
- `zustand@5.0.3` - Client state
- `axios@1.7.9` - HTTP client
- `react-hook-form@7.54.2` + `zod@3.24.1` - Forms
- `recharts@2.15.0` - Charts
- `shadcn@3.5.0` + `lucide-react` - UI
- `sonner@2.0.1` - Toasts

## 🔑 Authentication Flow

1. User logs in at `/login`
2. Backend returns JWT token
3. Token saved to localStorage + Zustand store
4. Axios adds token to all requests
5. 401 responses auto-redirect to login
6. Protected routes check auth status

## 📝 Usage Examples

### API Call Example
```typescript
import { useQuery } from '@tanstack/react-query';
import { leadsAPI } from '@/lib/api';

const { data } = useQuery({
  queryKey: ['leads'],
  queryFn: () => leadsAPI.getLeads({ limit: 10 }),
});
```

### Auth Store Example
```typescript
import { useAuthStore } from '@/stores/auth-store';

const { user, logout } = useAuthStore();
```

## 🛠️ Development

```bash
# Install dependencies
npm install

# Run dev server
npm run dev

# Build for production
npm run build
npm start

# Type checking
npm run type-check

# Lint code
npm run lint
```

## 📁 Project Structure

```
src/
├── app/                # Pages (App Router)
│   ├── login/         # ✅ Login page
│   ├── register/      # ✅ Register page
│   ├── dashboard/     # ⏳ To be built
│   ├── leads/         # ⏳ To be built
│   ├── scraping/      # ⏳ To be built
│   └── enrichment/    # ⏳ To be built
├── components/
│   └── ui/            # 16 Shadcn components
├── lib/
│   ├── api.ts         # ✅ Full API client
│   ├── auth.ts        # ✅ Auth utilities
│   └── utils.ts       # Shadcn utils
├── providers/
│   └── query-provider.tsx  # ✅ React Query
└── stores/
    └── auth-store.ts  # ✅ Zustand auth
```

## 🎯 Next Steps

1. Build dashboard with statistics and charts
2. Create leads data table with CRUD operations
3. Implement scraping job creation interface
4. Add email enrichment UI
5. Build settings page
6. Add navigation sidebar and header
7. Implement protected routes

## 🧪 Testing

1. Ensure backend is running on `http://localhost:8000`
2. Start frontend: `npm run dev`
3. Navigate to `http://localhost:3000`
4. Should redirect to `/login`
5. Test login with username: `VOK`, password: `password`
6. Should redirect to `/dashboard` (to be built)

## 🐛 Troubleshooting

**CORS Errors**: Ensure backend allows `http://localhost:3000`

**401 Errors**: Check JWT token in localStorage or try logging in again

**Module Errors**: Run `npm install`

---

**Status**: Foundation complete (auth, API, state). Feature pages pending.  
**Estimate**: ~30-40 components, ~3,000-4,000 lines remaining.
