# Football AI Frontend - Quick Start Guide

## 🎯 Setup Complete!

Your React + Tailwind CSS frontend for Football AI has been successfully created and configured!

## ⚡ Quick Start (2 minutes)

### 1. Start the Development Server
```bash
cd frontend
npm run dev
```

Open your browser and navigate to: **http://localhost:5173**

You should see the Football AI dashboard with:
- Hero section with main CTA
- Performance statistics (Accuracy, Predictions, Win Rate, Today's Matches)
- Top predictions cards
- Prediction history table
- Professional dark theme with gradient accents

### 2. Connect to Your Backend

The frontend is configured to proxy API requests to your backend. Make sure your FastAPI backend is running:

```bash
# In another terminal
python -m app.main
```

Update the API URL in `frontend/.env.local` if needed:
```env
VITE_API_URL=http://localhost:8000/api
```

### 3. Customize as Needed

All components are modular and easy to customize:
- Modify colors in `tailwind.config.js`
- Update components in `src/components/`
- Add new pages in `src/pages/`
- Update API endpoints in `src/utils/apiClient.js`

## 📦 What's Included

### Core Files
✅ React 18 app with Vite  
✅ Tailwind CSS configuration (dark theme)  
✅ PostCSS configuration  
✅ API client utility  
✅ Reusable components (Header, Footer, Cards, Table)  
✅ Responsive design (mobile/tablet/desktop)  
✅ Environment configuration

### Components
- **Header**: Navigation with logo and menu
- **Footer**: Links and company info
- **StatCard**: Key metrics display with trend indicators
- **PredictionCard**: Individual match prediction cards with odds
- **PredictionTable**: Prediction history with status and confidence

### Styling
- Custom Tailwind configuration with extended colors
- Dark theme (gray-900 background)
- Gradient effects
- Custom component classes (.card, .btn-*, .badge-*)
- Responsive grid layouts

## 🎨 Color Scheme

| Name | Hex | Usage |
|------|-----|-------|
| Primary | #0ea5e9 | Main actions, highlights |
| Secondary | #8b5cf6 | Secondary UI elements |
| Success | #10b981 | Positive outcomes |
| Warning | #f59e0b | Warnings, pending states |
| Danger | #ef4444 | Errors, incorrect predictions |

## 📱 Responsive Breakpoints

- **Mobile**: < 768px (single column)
- **Tablet**: 768px - 1024px (2 columns)
- **Desktop**: > 1024px (3-4 columns)

## 🔌 API Integration Points

The frontend expects your backend at `http://localhost:8000` with these endpoints:

```
GET  /api/predictions/todays         - Today's predictions
GET  /api/predictions/:id            - Specific prediction
GET  /api/matches                    - All matches
POST /api/predictions/send-sms       - Send via SMS
GET  /api/stats                      - Statistics
```

Update `src/utils/apiClient.js` if your endpoints differ.

## 📝 Key Files

```
frontend/
├── src/
│   ├── App.jsx                      # Main dashboard
│   ├── App.css                      # App styles
│   ├── index.css                    # Tailwind + custom CSS
│   ├── components/
│   │   ├── Header.jsx               # Navigation
│   │   ├── Footer.jsx               # Footer
│   │   ├── StatCard.jsx             # Stats display
│   │   ├── PredictionCard.jsx       # Prediction cards
│   │   └── PredictionTable.jsx      # Results table
│   └── utils/
│       └── apiClient.js             # API client
├── tailwind.config.js               # Tailwind config (extend this!)
├── vite.config.js                   # Vite + proxy config
├── .env.example                     # Environment template
└── README.md                        # Full documentation
```

## 🚀 Development Workflow

### Adding a New Component
```jsx
// src/components/MyComponent.jsx
export default function MyComponent() {
  return (
    <div className="card">
      <h2>My Component</h2>
    </div>
  )
}
```

### Fetching Data
```jsx
import { apiClient } from '../utils/apiClient'

useEffect(() => {
  apiClient.getTodaysPredictions()
    .then(data => setPredictions(data))
    .catch(error => console.error(error))
}, [])
```

### Using Custom Tailwind Classes
```html
<button className="btn-primary">Primary</button>
<button className="btn-secondary">Secondary</button>
<button className="btn-outline">Outline</button>

<div className="card">Card content</div>
<span className="badge badge-success">Success</span>
```

## 🛠️ Build & Deploy

### Production Build
```bash
npm run build        # Creates optimized dist/ folder
npm run preview      # Preview build locally
```

### Deploy to Production
1. Build: `npm run build`
2. Deploy `dist/` folder to:
   - Vercel: `vercel deploy`
   - Netlify: Drag & drop `dist`
   - AWS S3 + CloudFront
   - GitHub Pages
   - Any static hosting

## 📚 Next Steps

1. **Add More Pages**: Create pages directory and add routes
2. **State Management**: Consider Redux or Zustand for complex state
3. **Real API Integration**: Connect to your actual backend endpoints
4. **Authentication**: Add login/signup flows if needed
5. **Advanced Features**: Live updates, WebSockets for real-time data
6. **Testing**: Add Jest and React Testing Library

## 🐛 Troubleshooting

### Port Already in Use
```bash
# Use a different port
npm run dev -- --port 5174
```

### API Connection Issues
1. Make sure backend is running: `python -m app.main`
2. Check backend port: `lsof -i :8000`
3. Verify `VITE_API_URL` in `.env.local`
4. Check browser console for CORS errors

### Styling Not Applied
1. Make sure `npm install` completed
2. Try: `npm run build` then `npm run preview`
3. Check Tailwind config includes all template paths

## 📖 Resources

- [React Documentation](https://react.dev)
- [Vite Guide](https://vitejs.dev)
- [Tailwind CSS Docs](https://tailwindcss.com/docs)
- [Football AI Backend](../README.md)

## 💡 Pro Tips

- Use Tailwind's `@apply` directive for reusable classes
- Leverage `grid` and `flex` for layouts
- Use `gap-*` classes instead of manual margins
- Dark theme is set in `tailwind.config.js` - customize there
- Component library possibilities: Radix UI, Headless UI

## 🎉 You're All Set!

Your Football AI frontend is ready to go! Start with:
```bash
cd frontend && npm run dev
```

Enjoy building! 🚀
