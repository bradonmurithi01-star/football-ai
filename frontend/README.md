# Football AI - React Frontend

A modern, responsive React frontend for the Football AI prediction system built with Vite and Tailwind CSS.

## 🚀 Features

- **Real-time Predictions Dashboard** - View AI-powered football match predictions
- **Performance Analytics** - Track accuracy, win rates, and prediction history  
- **Responsive Design** - Works seamlessly on desktop, tablet, and mobile
- **Dark Mode UI** - Professional dark theme optimized for readability
- **SMS Integration** - Send predictions directly via SMS
- **Live Match Updates** - Real-time match status and odds

## 📋 Prerequisites

- Node.js 16.0 or higher
- npm or yarn package manager
- Backend API running on `http://localhost:8000`

## 🔧 Installation

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Create a `.env.local` file from `.env.example`:
```bash
cp .env.example .env.local
```

4. Update `.env.local` with your backend URL if needed:
```env
VITE_API_URL=http://localhost:8000/api
```

## 🏃 Development

Start the development server:
```bash
npm run dev
```

The app will be available at `http://localhost:5173`

## 🏗️ Build

Create a production build:
```bash
npm run build
```

Output will be in the `dist/` directory.

## 📁 Project Structure

```
frontend/
├── src/
│   ├── components/          # Reusable React components
│   │   ├── Header.jsx      # Navigation header
│   │   ├── Footer.jsx      # Footer component
│   │   ├── PredictionCard.jsx  # Match prediction card
│   │   ├── PredictionTable.jsx # Predictions table
│   │   └── StatCard.jsx    # Statistics display card
│   ├── utils/
│   │   └── apiClient.js    # Backend API client
│   ├── App.jsx             # Main app component
│   ├── App.css             # App styles
│   ├── index.css           # Global Tailwind styles
│   └── main.jsx            # React entry point
├── public/                 # Static assets
├── index.html             # HTML template
├── vite.config.js         # Vite configuration
├── tailwind.config.js     # Tailwind CSS configuration
├── postcss.config.js      # PostCSS configuration
└── package.json           # Dependencies and scripts
```

## 🎨 Styling

This project uses **Tailwind CSS** for styling with custom color schemes:

- **Primary**: Sky blue (#0ea5e9)
- **Secondary**: Purple (#8b5cf6)
- **Success**: Emerald green (#10b981)
- **Warning**: Amber (#f59e0b)
- **Danger**: Red (#ef4444)

Custom component classes:
- `.card` - Reusable card component
- `.btn-primary`, `.btn-secondary`, `.btn-outline` - Button styles
- `.badge-success`, `.badge-warning`, etc. - Status badges

## 🔌 API Integration

The app communicates with the backend through `src/utils/apiClient.js`.

## 📱 Responsive Design

Fully responsive across all devices with mobile-first approach.

## 🛠️ Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Create production build
- `npm run preview` - Preview production build locally

## 📞 Support

For issues, contact the development team or create an issue in the repository.
