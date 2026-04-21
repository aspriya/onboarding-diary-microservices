#!/bin/bash
set -e

AUTH="http://localhost:8001"
TASK="http://localhost:8002"
ISSUE="http://localhost:8003"
FEEDBACK="http://localhost:8004"
NOTE="http://localhost:8005"

ADMIN_PASS="${SEED_ADMIN_PASS:-Admin123!}"
MGR_PASS="${SEED_MGR_PASS:-Manager123!}"
R1_PASS="${SEED_R1_PASS:-Alice123!}"
R2_PASS="${SEED_R2_PASS:-Bobby123!}"

echo "=== Seeding Onboarding Diary Application ==="
echo ""

# 1. Register users
echo "1. Registering users..."

ADMIN_RESP=$(curl -s -X POST "$AUTH/api/auth/register" \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"admin@company.com\",\"password\":\"$ADMIN_PASS\",\"name\":\"Sarah Admin\",\"department\":\"HR\",\"start_date\":\"2025-01-15\"}")
echo "Admin registered: $(echo $ADMIN_RESP | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('user',{}).get('name','ERROR: '+str(d)))" 2>/dev/null)"
ADMIN_ID=$(echo $ADMIN_RESP | python3 -c "import sys,json; print(json.load(sys.stdin)['user']['id'])" 2>/dev/null)

docker exec onboarding-diary-microservices-auth-db-1 psql -U postgres -d auth_db -c "UPDATE users SET role='admin' WHERE email='admin@company.com';" > /dev/null 2>&1

ADMIN_LOGIN=$(curl -s -X POST "$AUTH/api/auth/login" \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"admin@company.com\",\"password\":\"$ADMIN_PASS\"}")
ADMIN_TOKEN=$(echo $ADMIN_LOGIN | python3 -c "import sys,json; print(json.load(sys.stdin)['token'])" 2>/dev/null)
echo "  Admin token obtained (role=admin)"

MGR_RESP=$(curl -s -X POST "$AUTH/api/auth/register" \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"manager@company.com\",\"password\":\"$MGR_PASS\",\"name\":\"John Manager\",\"department\":\"Engineering\",\"start_date\":\"2025-03-01\"}")
echo "Manager registered: $(echo $MGR_RESP | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('user',{}).get('name','ERROR: '+str(d)))" 2>/dev/null)"

docker exec onboarding-diary-microservices-auth-db-1 psql -U postgres -d auth_db -c "UPDATE users SET role='manager' WHERE email='manager@company.com';" > /dev/null 2>&1

MGR_LOGIN=$(curl -s -X POST "$AUTH/api/auth/login" \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"manager@company.com\",\"password\":\"$MGR_PASS\"}")
MGR_TOKEN=$(echo $MGR_LOGIN | python3 -c "import sys,json; print(json.load(sys.stdin)['token'])" 2>/dev/null)
echo "  Manager token obtained (role=manager)"

R1_RESP=$(curl -s -X POST "$AUTH/api/auth/register" \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"alice@company.com\",\"password\":\"$R1_PASS\",\"name\":\"Alice Johnson\",\"department\":\"Engineering\",\"start_date\":\"2026-04-01\"}")
echo "Recruit 1 registered: $(echo $R1_RESP | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('user',{}).get('name','ERROR: '+str(d)))" 2>/dev/null)"
R1_TOKEN=$(echo $R1_RESP | python3 -c "import sys,json; print(json.load(sys.stdin)['token'])" 2>/dev/null)
R1_ID=$(echo $R1_RESP | python3 -c "import sys,json; print(json.load(sys.stdin)['user']['id'])" 2>/dev/null)

R2_RESP=$(curl -s -X POST "$AUTH/api/auth/register" \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"bob@company.com\",\"password\":\"$R2_PASS\",\"name\":\"Bob Williams\",\"department\":\"Design\",\"start_date\":\"2026-04-10\"}")
echo "Recruit 2 registered: $(echo $R2_RESP | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('user',{}).get('name','ERROR: '+str(d)))" 2>/dev/null)"
R2_TOKEN=$(echo $R2_RESP | python3 -c "import sys,json; print(json.load(sys.stdin)['token'])" 2>/dev/null)
R2_ID=$(echo $R2_RESP | python3 -c "import sys,json; print(json.load(sys.stdin)['user']['id'])" 2>/dev/null)

echo ""

# 2. Create tasks (direct to task service with X-User headers)
echo "2. Creating tasks for Alice..."
create_task() {
  local USER_ID="$1" USER_EMAIL="$2" USER_ROLE="$3"
  local DATE="$4" TITLE="$5" DESC="$6" CATEGORY="$7" STATUS="$8" PRIORITY="$9"
  RESP=$(curl -s -X POST "$TASK/api/tasks" \
    -H "Content-Type: application/json" \
    -H "X-User-Id: $USER_ID" \
    -H "X-User-Email: $USER_EMAIL" \
    -H "X-User-Role: $USER_ROLE" \
    -d "{\"date\":\"$DATE\",\"title\":\"$TITLE\",\"description\":\"$DESC\",\"category\":\"$CATEGORY\",\"status\":\"$STATUS\",\"priority\":\"$PRIORITY\"}")
  echo "  $(echo $RESP | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('title','ERROR: '+str(d)))" 2>/dev/null)"
}

create_task "$R1_ID" "alice@company.com" "recruit" "2026-04-01" "Set up development environment" "Install IDE, configure Git, set up local dev tools" "Setup" "Completed" "High"
create_task "$R1_ID" "alice@company.com" "recruit" "2026-04-02" "Complete security training" "Finish the online security awareness training module" "Learning" "InProgress" "High"
create_task "$R1_ID" "alice@company.com" "recruit" "2026-04-03" "Read engineering handbook" "Go through the team engineering handbook and coding standards" "Documentation" "InProgress" "Medium"
create_task "$R1_ID" "alice@company.com" "recruit" "2026-04-05" "Set up VPN access" "Request and configure VPN access for remote work" "Setup" "NotStarted" "Medium"
create_task "$R1_ID" "alice@company.com" "recruit" "2026-04-07" "Meet team members" "Schedule 1:1 meetings with all team members" "Meeting" "NotStarted" "Low"

echo "Creating tasks for Bob..."
create_task "$R2_ID" "bob@company.com" "recruit" "2026-04-10" "Review design system" "Study the existing design system and component library" "Learning" "InProgress" "High"
create_task "$R2_ID" "bob@company.com" "recruit" "2026-04-11" "Set up Figma account" "Get access to team Figma workspace" "Setup" "Completed" "Medium"
create_task "$R2_ID" "bob@company.com" "recruit" "2026-04-14" "Create first mockup" "Design a mockup for the assigned feature" "Development" "NotStarted" "High"

echo ""

# 3. Create issues (direct to issue service with Bearer token)
echo "3. Creating issues..."
create_issue() {
  local TOKEN="$1" DATE="$2" TITLE="$3" DESC="$4" SEVERITY="$5" STATUS="$6"
  RESP=$(curl -s -X POST "$ISSUE/api/issues" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer $TOKEN" \
    -d "{\"date\":\"$DATE\",\"title\":\"$TITLE\",\"description\":\"$DESC\",\"severity\":\"$SEVERITY\",\"status\":\"$STATUS\"}")
  echo "  $(echo $RESP | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('title','ERROR: '+str(d)))" 2>/dev/null)"
}

create_issue "$R1_TOKEN" "2026-04-02" "Cannot access internal wiki" "Getting 403 error when trying to access the company wiki. Need permissions to be updated." "High" "Open"
create_issue "$R1_TOKEN" "2026-04-03" "Laptop trackpad not working" "The trackpad on my issued laptop stops responding intermittently" "Medium" "InProgress"
create_issue "$R1_TOKEN" "2026-04-01" "Email signature template needed" "Need the official company email signature template" "Low" "Resolved"

echo ""

# 4. Create feedback (direct to feedback service with Bearer token)
echo "4. Creating feedback..."
create_feedback() {
  local TOKEN="$1" DATE="$2" SUBJECT="$3" TYPE="$4" DETAILS="$5"
  RESP=$(curl -s -X POST "$FEEDBACK/api/feedback" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer $TOKEN" \
    -d "{\"date\":\"$DATE\",\"subject\":\"$SUBJECT\",\"type\":\"$TYPE\",\"details\":\"$DETAILS\"}")
  echo "  $(echo $RESP | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('subject','ERROR: '+str(d)))" 2>/dev/null)"
}

create_feedback "$R1_TOKEN" "2026-04-02" "Great onboarding experience" "Positive" "The onboarding process has been really smooth. The documentation is clear and team is very welcoming."
create_feedback "$R1_TOKEN" "2026-04-05" "Need more pair programming sessions" "Suggestion" "I think having more pair programming sessions in the first week would help new hires get up to speed faster."
create_feedback "$R1_TOKEN" "2026-04-01" "Office tour was helpful" "Positive" "The office tour on the first day was very well organized and helped me find everything I needed."
create_feedback "$R2_TOKEN" "2026-04-12" "Design tools are excellent" "Positive" "The design tooling and Figma workspace setup is top-notch. Everything was ready on day one."

echo ""

# 5. Create notes (direct to note service with Bearer token)
echo "5. Creating notes..."
create_note() {
  local TOKEN="$1" DATE="$2" TITLE="$3" CONTENT="$4" TAGS="$5"
  RESP=$(curl -s -X POST "$NOTE/api/notes" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer $TOKEN" \
    -d "{\"date\":\"$DATE\",\"title\":\"$TITLE\",\"content\":\"$CONTENT\",\"tags\":$TAGS}")
  echo "  $(echo $RESP | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('title','ERROR: '+str(d)))" 2>/dev/null)"
}

create_note "$R1_TOKEN" "2026-04-01" "Team standup notes" "Daily standup at 9:30 AM. Share what you did yesterday, what you plan to do today, and any blockers." '["meetings","daily"]'
create_note "$R1_TOKEN" "2026-04-02" "Git workflow" "Use feature branches, create PRs for all changes, require at least 1 approval before merge." '["engineering","git"]'
create_note "$R1_TOKEN" "2026-04-07" "First sprint retrospective" "Key takeaways: improve documentation, add more automated tests, schedule regular knowledge sharing sessions." '["meetings","retro"]'
create_note "$R2_TOKEN" "2026-04-11" "Design system conventions" "Use 8px grid system. Primary color: #3B82F6. Follow Material Design 3 guidelines." '["design","conventions"]'

echo ""
echo "=== Seed Data Complete ==="
echo ""
echo "Login credentials (passwords from SEED_*_PASS env vars):"
echo "  Admin:    admin@company.com"
echo "  Manager:  manager@company.com"
echo "  Recruit:  alice@company.com"
echo "  Recruit:  bob@company.com"
echo ""
echo "Frontend: http://localhost:3000"
echo "Gateway:  http://localhost:8000"
