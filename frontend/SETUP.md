# Smart Irrigation System - Setup Guide

## Quick Start

1. **Install Dependencies**
```bash
npm install
```

2. **Start Development Server**
```bash
npm run dev
```

The application will be available at `http://localhost:5173`

3. **Build for Production**
```bash
npm run build
```

4. **Preview Production Build**
```bash
npm run preview
```

## Application Structure

### Pages (5 Main Routes)

1. **Dashboard (/)** - Home page with real-time moisture monitoring
   - Large circular moisture gauge
   - "Water Now" action button
   - Pump status card
   - Weather forecast

2. **Monitor (/monitor)** - Historical data and analytics
   - Moisture trend line chart
   - Water usage bar chart
   - Statistics cards
   - Current conditions

3. **Schedule (/schedule)** - AI-powered irrigation planning
   - AI recommendation card
   - 3-day schedule timeline
   - Smart mode toggle

4. **Settings (/settings)** - Configuration and preferences
   - Notifications settings
   - Farm details
   - Moisture thresholds
   - System settings

5. **Activity (/activity)** - Event history log
   - Filterable activity list
   - Grouped by date
   - Expandable details

### Key Features

✅ **Mobile-First Design** - Optimized for 320px-2560px screens
✅ **Touch-Friendly** - 48x48px minimum touch targets
✅ **High Contrast** - Readable in bright sunlight
✅ **Offline Support** - PWA with service worker
✅ **Accessible** - WCAG 2.1 AA compliant
✅ **Responsive Charts** - Recharts with touch support
✅ **State Management** - Zustand for global state
✅ **Mock API** - Ready for backend integration

### Color Coding

- 🟢 **Green (#10b981)** - Good/Safe status
- 🟡 **Amber (#f59e0b)** - Warning/Attention
- 🔴 **Red (#ef4444)** - Danger/Urgent
- 🔵 **Blue (#3b82f6)** - Water/Active
- ⚫ **Gray (#6b7280)** - Neutral/Inactive

### Mock Data

The application currently uses mock data from `src/services/mockData.js`. To connect to a real API:

1. Open `src/services/api.js`
2. Set `USE_MOCK = false`
3. Update `API_BASE` with your API URL
4. Implement the real API endpoints

### API Endpoints (to be implemented)

```
GET  /api/v1/sensor/latest          - Get current sensor data
GET  /api/v1/sensor/history         - Get historical data
GET  /api/v1/pump/status            - Get pump status
POST /api/v1/pump/control           - Control pump (on/off)
GET  /api/v1/schedule/recommendation - Get AI recommendation
GET  /api/v1/schedule/upcoming      - Get upcoming schedule
POST /api/v1/schedule/update        - Update schedule
GET  /api/v1/settings               - Get settings
PUT  /api/v1/settings               - Update settings
GET  /api/v1/activity               - Get activity log
GET  /api/v1/weather/forecast       - Get weather forecast
```

## Testing Checklist

### Responsive Design
- [ ] Test on mobile (320px-640px)
- [ ] Test on tablet (641px-1024px)
- [ ] Test on desktop (1025px+)

### Functionality
- [ ] Dashboard loads with moisture gauge
- [ ] "Water Now" button shows confirmation modal
- [ ] Monitor page displays charts correctly
- [ ] Schedule page shows AI recommendations
- [ ] Settings save and persist
- [ ] Activity log filters work
- [ ] Bottom navigation works on all pages

### Accessibility
- [ ] Keyboard navigation works
- [ ] Screen reader compatible
- [ ] Color contrast meets WCAG AA
- [ ] Touch targets are 48x48px minimum
- [ ] Focus indicators visible

### Performance
- [ ] First load under 3 seconds
- [ ] Smooth animations
- [ ] No layout shifts
- [ ] Charts render quickly

## Deployment

### Netlify (Recommended)
```bash
npm run build
# Deploy the 'dist' folder to Netlify
```

### Vercel
```bash
npm run build
# Deploy the 'dist' folder to Vercel
```

### Custom Server
```bash
npm run build
# Serve the 'dist' folder with any static file server
```

## Environment Variables

Create a `.env` file for environment-specific configuration:

```env
VITE_API_BASE_URL=https://your-api.com/api/v1
VITE_APP_NAME=Smart Irrigation
VITE_ENABLE_PWA=true
```

## Troubleshooting

### Dependencies won't install
```bash
# Clear npm cache
npm cache clean --force
# Delete node_modules and package-lock.json
rm -rf node_modules package-lock.json
# Reinstall
npm install
```

### Port already in use
```bash
# Use a different port
npm run dev -- --port 3000
```

### Build fails
```bash
# Check for TypeScript errors
npm run lint
# Clear cache and rebuild
rm -rf dist node_modules/.vite
npm run build
```

## Browser Support

- ✅ Chrome/Edge 90+
- ✅ Firefox 88+
- ✅ Safari 14+
- ✅ iOS Safari 14+
- ✅ Chrome Mobile 90+

## Next Steps

1. **Backend Integration** - Connect to real API
2. **Authentication** - Add user login
3. **Push Notifications** - Implement web push
4. **Localization** - Add Arabic (RTL) support
5. **Analytics** - Add usage tracking
6. **Testing** - Add unit and E2E tests

## Support

For questions or issues:
- Email: support@smartirrigation.tn
- Documentation: See README.md

---

Built with ❤️ for farmers in rural Tunisia
