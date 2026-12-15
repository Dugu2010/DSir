#!/bin/bash
# Verify DSir setup

echo "Verifying DSir setup..."

# Check backend files
echo ""
echo "Backend structure:"
[ -f backend/requirements.txt ] && echo "  OK requirements.txt" || echo "  MISSING requirements.txt"
[ -f backend/app/main.py ] && echo "  OK app/main.py" || echo "  MISSING app/main.py"
[ -f backend/app/core/config.py ] && echo "  OK app/core/config.py" || echo "  MISSING app/core/config.py"
[ -f backend/prisma/schema.prisma ] && echo "  OK prisma/schema.prisma" || echo "  MISSING prisma/schema.prisma"
[ -f backend/alembic.ini ] && echo "  OK alembic.ini" || echo "  MISSING alembic.ini"
[ -f backend/.env ] && echo "  OK .env" || echo "  MISSING .env"

# Check frontend files
echo ""
echo "Frontend structure:"
[ -f frontend/package.json ] && echo "  OK package.json" || echo "  MISSING package.json"
[ -f frontend/tsconfig.json ] && echo "  OK tsconfig.json" || echo "  MISSING tsconfig.json"
[ -f frontend/tailwind.config.ts ] && echo "  OK tailwind.config.ts" || echo "  MISSING tailwind.config.ts"
[ -f frontend/src/app/layout.tsx ] && echo "  OK src/app/layout.tsx" || echo "  MISSING src/app/layout.tsx"
[ -f "frontend/src/app/(dashboard)/page.tsx" ] && echo "  OK src/app/(dashboard)/page.tsx" || echo "  MISSING src/app/(dashboard)/page.tsx"
[ -f frontend/src/styles/globals.css ] && echo "  OK src/styles/globals.css" || echo "  MISSING src/styles/globals.css"
[ -f frontend/.env.local ] && echo "  OK .env.local" || echo "  MISSING .env.local"

# Check key components
echo ""
echo "UI Components:"
[ -f frontend/src/components/ui/button.tsx ] && echo "  OK button" || echo "  MISSING button"
[ -f frontend/src/components/ui/input.tsx ] && echo "  OK input" || echo "  MISSING input"
[ -f frontend/src/components/ui/card.tsx ] && echo "  OK card" || echo "  MISSING card"
[ -f frontend/src/components/ui/dialog.tsx ] && echo "  OK dialog" || echo "  MISSING dialog"
[ -f frontend/src/components/ui/select.tsx ] && echo "  OK select" || echo "  MISSING select"
[ -f frontend/src/components/ui/tabs.tsx ] && echo "  OK tabs" || echo "  MISSING tabs"

# Check layout components
echo ""
echo "Layout Components:"
[ -f frontend/src/components/layout/sidebar.tsx ] && echo "  OK sidebar" || echo "  MISSING sidebar"
[ -f frontend/src/components/layout/header.tsx ] && echo "  OK header" || echo "  MISSING header"

# Check auth pages
echo ""
echo "Auth Pages:"
[ -f frontend/src/app/\(auth\)/signin/page.tsx ] && echo "  OK signin" || echo "  MISSING signin"
[ -f frontend/src/app/\(auth\)/signup/page.tsx ] && echo "  OK signup" || echo "  MISSING signup"
[ -f frontend/src/app/\(auth\)/onboarding/page.tsx ] && echo "  OK onboarding" || echo "  MISSING onboarding"

# Check types
echo ""
echo "Type Definitions:"
[ -f frontend/src/types/index.ts ] && echo "  OK types/index.ts" || echo "  MISSING types/index.ts"

# Check Docker
echo ""
echo "Docker:"
[ -f docker-compose.yml ] && echo "  OK docker-compose.yml" || echo "  MISSING docker-compose.yml"
[ -f backend/Dockerfile ] && echo "  OK backend/Dockerfile" || echo "  MISSING backend/Dockerfile"
[ -f frontend/Dockerfile ] && echo "  OK frontend/Dockerfile" || echo "  MISSING frontend/Dockerfile"

echo ""
echo "Verification complete!"
echo ""
echo "Next steps:"
echo "  1. Run: ./scripts/dev-setup.sh"
echo "  2. Or start manually with: docker-compose up -d"