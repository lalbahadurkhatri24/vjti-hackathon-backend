-- Existing Database Schema for refernce
-- TABLE: public.leads
-- Columns: id, event_id, name, email, linkedin_url, company, role, industry, location, description, status, created_at

-- TABLE: public.outreach
-- Columns: id, lead_id (FK), type ('email' or 'reply'), content, status, sent_at, created_at

-- The backend scripts (personalized_mailer.py and reply_monitor.py) 
-- and the frontend (OutreachDashboard.jsx) are now synced with this schema.
