from fpdf import FPDF
import os

import os

class PDF(FPDF):

    def header(self):
        if self.page_no() > 1:
            self.set_font("Helvetica", "I", 8)
            self.set_text_color(130, 130, 130)
            self.cell(0, 6, "MovieSphere - Project Report", align="L")
            self.cell(0, 6, f"Page {self.page_no()}", align="R", new_x="LMARGIN", new_y="NEXT")
            self.line(10, 14, 200, 14)
            self.ln(4)

    def footer(self):
        if self.page_no() == 1:
            self.set_y(-20)
            self.set_font("Helvetica", "I", 8)
            self.set_text_color(130, 130, 130)
            self.cell(0, 10, "MovieSphere - All-in-One Streaming Platform | AI-Powered | Open Source", align="C")

    def chapter_title(self, title, size=16):
        self.set_font("Helvetica", "B", size)
        self.set_text_color(30, 30, 80)
        self.cell(0, 10, title, new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(79, 70, 229)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(4)

    def subtitle(self, text):
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(60, 60, 120)
        self.cell(0, 8, text, new_x="LMARGIN", new_y="NEXT")
        self.ln(1)

    def body_text(self, text):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(50, 50, 50)
        self.multi_cell(0, 5.5, text)
        self.ln(2)

    def bullet(self, text):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(50, 50, 50)
        self.cell(5, 5.5, "-")
        self.multi_cell(0, 5.5, text)

    def bold_bullet(self, bold_part, rest):
        self.cell(5, 5.5, "-")
        self.set_font("Helvetica", "B", 10)
        w = self.get_string_width(bold_part) + 1
        self.cell(w, 5.5, bold_part)
        self.set_font("Helvetica", "", 10)
        self.multi_cell(0, 5.5, rest)


pdf = PDF(orientation="P", unit="mm", format="A4")
pdf.set_auto_page_break(auto=True, margin=20)

# PAGE 1: TITLE PAGE
pdf.add_page()
pdf.ln(35)
pdf.set_font("Helvetica", "B", 36)
pdf.set_text_color(79, 70, 229)
pdf.cell(0, 14, "MovieSphere", align="C", new_x="LMARGIN", new_y="NEXT")
pdf.set_font("Helvetica", "", 16)
pdf.set_text_color(100, 100, 140)
pdf.cell(0, 10, "All-in-One AI-Powered Streaming Platform", align="C", new_x="LMARGIN", new_y="NEXT")
pdf.ln(6)
pdf.set_draw_color(79, 70, 229)
pdf.line(60, pdf.get_y(), 150, pdf.get_y())
pdf.ln(8)
pdf.set_font("Helvetica", "", 11)
pdf.set_text_color(80, 80, 80)
pdf.cell(0, 6, "Discover  -  Watch Together  -  Play Trivia  -  Earn Credits", align="C", new_x="LMARGIN", new_y="NEXT")
pdf.ln(20)

pdf.set_fill_color(245, 245, 255)
pdf.set_draw_color(200, 200, 230)
pdf.rect(15, pdf.get_y(), 180, 55, style="DF")
y_start = pdf.get_y() + 3
pdf.set_xy(20, y_start)
pdf.set_font("Helvetica", "B", 11)
pdf.set_text_color(60, 60, 120)
pdf.cell(0, 6, "Technology Stack", new_x="LMARGIN", new_y="NEXT")
pdf.set_x(20)
stack = [
    ("Backend: ", "Python / FastAPI / Supabase"),
    ("Frontend: ", "React 18 / Vite / Tailwind CSS"),
    ("Realtime: ", "LiveKit Cloud (WebRTC)"),
    ("AI: ", "Groq Cloud (Llama 3, Qwen, GPT-OSS)"),
    ("APIs: ", "TMDB, YouTube Data v3, GIPHY, iTunes"),
    ("Auth: ", "Supabase Auth (Email + Google OAuth)"),
    ("Push: ", "VAPID Web Push / Service Worker"),
    ("Deploy: ", "Vercel (Serverless) / Docker"),
]
for bold, rest in stack:
    pdf.set_x(22)
    pdf.set_font("Helvetica", "B", 9.5)
    pdf.cell(18, 5, bold)
    pdf.set_font("Helvetica", "", 9.5)
    pdf.cell(0, 5, rest, new_x="LMARGIN", new_y="NEXT")

pdf.ln(25)
pdf.set_font("Helvetica", "I", 9)
pdf.set_text_color(120, 120, 120)
pdf.cell(0, 5, "Project Report  |  2026  |  Open Source (MIT)", align="C", new_x="LMARGIN", new_y="NEXT")

# PAGE 2: PROBLEM & SOLUTION / FEATURES
pdf.add_page()
pdf.chapter_title("The Problem")
pdf.body_text(
    "Streaming today is fragmented. Content is scattered across Netflix, Prime Video, Disney+, "
    "YouTube, and a dozen other platforms. Watching with friends requires third-party browser "
    "extensions, each with its own setup and limitations. There is no unified place to discover "
    "content, watch together in real time, engage with movie trivia, and track your viewing "
    "habits - all without juggling multiple subscriptions and accounts."
)
pdf.chapter_title("The Solution: MovieSphere")
pdf.body_text(
    "MovieSphere is a full-featured streaming platform that aggregates movies and TV shows "
    "from TMDB, provides real-time watch parties via WebRTC, offers daily AI-generated trivia "
    "quizzes, and gamifies the experience with a daily credit system. It is a single, open-source "
    "application that replaces the need for multiple streaming services and third-party watch "
    "party tools."
)
pdf.chapter_title("Key Features", 14)
features = [
    ("Content Discovery: ", "Browse trending, top-rated, upcoming, and seasonal releases with genre filtering. A monthly calendar view shows release dates with poster thumbnails."),
    ("Smart Search: ", "Search across movies, TV shows, actors, and soundtracks from a single search bar with instant results."),
    ("Real-Time Watch Parties: ", "Create or join rooms with LiveKit WebRTC. Share your camera, send emoji reactions, chat, and watch synchronized video together. QR codes make joining instant."),
    ("AI Trivia Quiz: ", "Five fresh multiple-choice questions generated by Groq AI on every visit. Answer within 10 seconds to earn credits. Random model selection from 5 LLMs for variety."),
    ("Daily Credit System: ", "100 free credits reset daily. Stream a movie (2 credits), TV episode (1 credit), or browse (1 credit). Trivia is free and rewards correct answers."),
    ("AI Trailer Notifications: ", "Push notifications with Groq-generated creative text, sent 3 times daily via cron jobs. Catchy titles and emojis are rewritten each time."),
    ("YouTube Reels: ", "A curated feed of short-form video content across 7 categories - trailers, fan edits, behind-the-scenes, bloopers, and more."),
    ("Rich Social Sharing: ", "Every movie and TV show link renders server-side Open Graph HTML with Schema.org JSON-LD, delivering rich previews on WhatsApp, Facebook, Twitter, and Gmail."),
]
for bold, rest in features:
    pdf.bold_bullet(bold, rest)
    pdf.ln(1.5)

# PAGE 3: ARCHITECTURE & INTEGRATIONS
pdf.add_page()
pdf.chapter_title("System Architecture")
pdf.body_text(
    "MovieSphere follows a modern two-tier architecture with a FastAPI backend and a React "
    "single-page application frontend, both deployed on Vercel's serverless edge network."
)
pdf.subtitle("Backend (FastAPI)")
pdf.body_text(
    "The API layer runs Python 3.11 with FastAPI, split into 26 route modules covering "
    "authentication, content browsing, streaming, watch parties, trivia, notifications, "
    "credits, and social sharing. A custom ASGI middleware handles credit deduction transparently "
    "before every request. JWT authentication uses local JWKS verification with Supabase fallback. "
    "An auto-refresh token mechanism prevents session interruptions."
)
pdf.subtitle("Frontend (React + Vite)")
pdf.body_text(
    "The SPA has 20+ routes across 16 page components, with shared layout, sidebar navigation, "
    "and context providers for auth, theme, credits, and push notifications. The design is fully "
    "responsive using Tailwind CSS, supporting mobile, tablet, and desktop viewports."
)
pdf.subtitle("Database (Supabase)")
pdf.body_text(
    "PostgreSQL on Supabase with 14 tables: user credentials, favorites, watch later lists, "
    "continue watching progress, comments, credit balances, trivia sessions and scores, "
    "watch party rooms, push notification subscriptions, reels cache, and experience tracking. "
    "Row-Level Security is enabled for user data isolation."
)
pdf.chapter_title("External Integrations", 14)
integrations = [
    ("TMDB: ", "All media metadata - posters, backdrops, cast, crew, genres, ratings, trailers, recommendations, trending, seasons, and episodes."),
    ("LiveKit Cloud: ", "WebRTC infrastructure for watch party rooms - video/audio streaming, data channels for chat, and token-based access."),
    ("Groq Cloud: ", "Low-latency LLM inference for trivia question generation (5 models), AI chat, vision analysis, movie identification, and notification text."),
    ("YouTube Data v3: ", "Short-form reel discovery across 7 categories with duration-based filtering and behind-the-scenes video feeds."),
    ("Supabase: ", "Authentication (email + Google OAuth), PostgreSQL database, and file storage for user uploads."),
    ("GIPHY + iTunes: ", "GIF search and soundtrack/music discovery integrated directly into the platform."),
]
for bold, rest in integrations:
    pdf.bold_bullet(bold, rest)
    pdf.ln(1.5)

# PAGE 4: AI INTEGRATION & DIFFERENTIATORS
pdf.add_page()
pdf.chapter_title("AI & Machine Learning")
pdf.body_text(
    "AI is not a gimmick in MovieSphere - it is woven into the core experience across three "
    "distinct use cases, all powered by Groq Cloud's ultra-low-latency inference."
)
pdf.subtitle("1. Daily Trivia Quiz (Interactive)")
pdf.body_text(
    "Every visit to the trivia page triggers a fresh Groq API call generating 5 multiple-choice "
    "questions about movies and TV shows. We randomly select from 5 different models for each "
    "generation: qwen/qwen3-32b, groq/compound, meta-llama/llama-4-scout-17b-16e-instruct, "
    "openai/gpt-oss-120b, and llama-3.3-70b-versatile. This guarantees variety and tests "
    "different model strengths. Questions are stored in per-user sessions, and a 10-second "
    "animated timer drives engagement. Correct answers earn +2 credits, capped at the daily "
    "100-credit limit."
)
pdf.subtitle("2. AI Trailer Push (Automated)")
pdf.body_text(
    "Three times daily (12:00, 16:00, 21:00 UTC), a cron job fetches fresh trailers from TMDB, "
    "sends each to Groq with a prompt requesting a catchy notification title and body with emojis. "
    "The result is pushed to all subscribed users via VAPID web push. Each notification is "
    "unique - no static templates, no boring text."
)
pdf.subtitle("3. AI Movie Assistant (Conversational)")
pdf.body_text(
    "The AI chat endpoint accepts natural language queries about movies and TV shows. It can "
    "identify a movie from a plot description (text-to-ID), analyze uploaded images via Llama 4 "
    "Scout's vision capabilities, generate natural-language summaries from raw TMDB metadata, "
    "and provide conversational recommendations. All responses are generated live with no caching."
)
pdf.subtitle("4. AI Recommendation Engine")
pdf.body_text(
    "Beyond TMDB's collaborative filtering, Groq powers an AI-driven recommendation endpoint "
    "that considers watched history, genre preferences, and natural-language prompts to suggest "
    "content a user might enjoy."
)
pdf.chapter_title("What Makes MovieSphere Different", 14)
diffs = [
    "Unified platform - no hopping between services or browser extensions",
    "Real-time watch parties with cameras, not just synchronized playback",
    "AI integrated into engagement (trivia), retention (notifications), and discovery (chat)",
    "Gamified credit economy that rewards daily participation",
    "Server-side OG rendering for professional social sharing on every platform",
    "Zero subscription cost - open source MIT license, self-hostable",
]
for d in diffs:
    pdf.bullet(d)
    pdf.ln(1)

# PAGE 5: UX, TARGET AUDIENCE & CONCLUSION
pdf.add_page()
pdf.chapter_title("User Experience")
pdf.body_text(
    "The interface features a dark theme optimized for extended viewing sessions. Navigation is "
    "split between a collapsible sidebar (desktop) and a bottom drawer (mobile), giving access "
    "to all sections within two taps. The cinema mode hides all chrome for immersive playback, "
    "while watch party overlays remain accessible as draggable elements. The experience is "
    "consistent across desktop, tablet, and mobile with responsive layouts at every breakpoint."
)
pdf.subtitle("Mobile & PWA")
pdf.body_text(
    "MovieSphere is a progressive web application with service worker push notifications, "
    "touch-friendly UI, and responsive Tailwind CSS. On Android Chrome and iPhone Safari "
    "(Add to Home Screen), it behaves like a native app with push notification support "
    "and full-screen immersion."
)
pdf.chapter_title("Target Audience")
pdf.body_text(
    "MovieSphere is built for movie buffs and casual streamers who want a unified, social "
    "streaming experience without jumping between Netflix, Prime, YouTube, and separate apps "
    "to watch with friends. It serves movie and TV fans who browse trending and top-rated "
    "releases aggregated in one place; social watchers who host real-time watch parties with "
    "live video and chat; trivia and gamification seekers drawn to the daily AI quiz and "
    "credit economy; users tired of algorithm bubbles who prefer conversational AI "
    "recommendations; and mobile-first users who expect push notifications and responsive design."
)
pdf.chapter_title("Conclusion")
pdf.body_text(
    "MovieSphere demonstrates that a single, open-source application can replace the fragmented "
    "streaming experience of today. By combining content discovery, real-time social viewing, "
    "AI-powered engagement, and a gamified credit system, it delivers a cohesive platform that "
    "rivals commercial services in scope while remaining free and transparent. The project is "
    "fully operational with 26 API endpoints, 20 frontend pages, 14 database tables, and "
    "8 external integrations - all working together in production on Vercel's serverless edge."
)
pdf.ln(4)
pdf.subtitle("Project Links")
pdf.set_font("Courier", "", 9)
links = [
    ("Live App: ", "https://movie-sphere-sigma.vercel.app"),
    ("API: ", "https://movie-sphere-backend.vercel.app"),
    ("Repository: ", "https://github.com/MuhammadHamza123c/MovieSphere"),
    ("Demo Video: ", "https://youtu.be/55KF_V-PMeQ"),
]
for bold, url in links:
    pdf.set_x(20)
    pdf.set_font("Courier", "B", 9)
    pdf.cell(22, 5.5, bold)
    pdf.set_font("Courier", "", 9)
    pdf.cell(0, 5.5, url, new_x="LMARGIN", new_y="NEXT")
pdf.ln(6)
pdf.set_font("Helvetica", "I", 9)
pdf.set_text_color(130, 130, 130)
pdf.cell(0, 5, "MovieSphere is open source under the MIT License.", align="C", new_x="LMARGIN", new_y="NEXT")

out = r"C:\Code\MovieSphere\MovieSphere_Project_Report.pdf"
pdf.output(out)
print(f"PDF saved to: {out}")
