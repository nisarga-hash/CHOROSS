# Choros - Security & OTP Implementation Setup Guide

## Changes Made

### 1. Backend Updates (`backend.py`)

#### Removed Features
- ❌ Summarize functionality (transformer pipeline)
- ❌ Translate functionality (GoogleTranslator)
- Both removed due to no internet connection availability

#### New Features
- ✅ **Secure OTP Email System** - Uses Gmail SMTP with SSL encryption
- ✅ **Email Validation** - Validates email format before accepting
- ✅ **Password Strength Validation**:
  - Minimum 8 characters
  - At least 1 uppercase letter
  - At least 1 lowercase letter
  - At least 1 number
  - At least 1 special character (!@#$%^&*(),.?":{}|<>)
- ✅ **Username Validation**:
  - 3-20 characters
  - Alphanumeric, underscores, and hyphens only
  - No explicit or abusive content
- ✅ **Rate Limiting** - Prevents OTP spam (30-second cooldown)
- ✅ **OTP Expiry** - OTPs expire after 5 minutes
- ✅ **Security Best Practices**:
  - Environment variables for all secrets (EMAIL, APP_PASSWORD)
  - OTP never printed to frontend
  - Sensitive data not logged

#### New Endpoints
1. **POST /api/auth/signup-otp** - Request OTP for signup
   - Input: `{ email }`
   - Returns: `{ success: true, message: "OTP sent to email" }`

2. **POST /api/auth/verify-signup-otp** - Verify OTP and create account
   - Input: `{ email, otp, password, name, createdAt }`
   - Returns: `{ user: {...} }` (auto-logs in user)

3. **POST /api/auth/request-otp** - Request OTP for password reset (updated)
   - Input: `{ email, purpose: "password_reset" }`
   - Returns: `{ success: true, message: "OTP sent to email" }`

### 2. Database Updates (`database.py`)

#### Schema Changes
- **OTP Table** - Updated to include:
  - `email` (PRIMARY KEY)
  - `otp` - 6-digit code
  - `purpose` - "signup" or "password_reset"
  - `expiresAt` - ISO timestamp for expiry checking

#### New Functions
- `user_exists(email)` - Check if user already registered
- `verify_otp(email, otp)` - Verify OTP and check expiry
- `delete_otp(email)` - Remove OTP after verification
- `verify_and_change_password()` - Updated to check OTP expiry

### 3. Frontend Updates

#### AuthPage.tsx - Complete Rewrite
**New Signup Flow:**
1. User enters name, email, password
2. Frontend validates inputs locally:
   - Email format validation
   - Password strength validation
   - Username validation
3. User clicks "Continue"
4. OTP sent to email
5. User enters 6-digit OTP
6. Account created and user auto-logged in

**Validation Messages:**
- Email: "Invalid email format"
- Password: Specific requirements (length, uppercase, lowercase, number, special char)
- Username: "Username can only contain letters, numbers, underscores, and hyphens"

#### NotesPage.tsx - Cleanup
- ❌ Removed Summarize button
- ❌ Removed Translate button
- ❌ Removed language selector
- ❌ Removed online/offline status checking
- ✅ Cleaner, simpler note interface

#### store.ts - New Auth Functions
```typescript
signupRequestOtp(email: string) - Request OTP for signup
signupVerifyOtp(email, otp, password, name) - Complete signup with OTP
```

## Setup Instructions

### Step 1: Environment Setup

1. Create a `.env` file in the project root (copy from `.env.example`)
2. Set up Gmail credentials:
   ```bash
   EMAIL=your-gmail@gmail.com
   APP_PASSWORD=xxxx xxxx xxxx xxxx
   ```

**To get Gmail App Password:**
1. Go to https://myaccount.google.com/apppasswords
2. Select "Mail" and "Windows Computer" (or your device)
3. Google will generate a 16-character password
4. Copy it to `.env` as `APP_PASSWORD`

### Step 2: Install Python Dependencies

```bash
pip install python-dotenv smtplib
```

### Step 3: Update Database

The database schema will auto-update on startup. However, existing databases will need migration:

```python
# Run in Python console if needed
import database as db
db.init_db()
```

### Step 4: Start Backend

```bash
python backend.py
```

Check the output:
```
🚀 Starting Choros backend...
📧 Email configured: Yes
```

### Step 5: Test OTP System

1. **Signup with OTP:**
   - Go to Choros → Sign Up
   - Enter name (3-20 chars, alphanumeric)
   - Enter email (valid format)
   - Enter password (8+ chars, uppercase, lowercase, number, special char)
   - Click "Continue"
   - Check email for OTP
   - Enter OTP and create account

2. **Password Recovery:**
   - Go to Settings → Change Password
   - Enter email
   - Check email for OTP
   - Enter OTP and new password
   - Confirm password

## Validation Rules

### Email
```
Pattern: /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/
Example: user@example.com ✓
Example: user@local ✗ (missing TLD)
```

### Password
- Minimum 8 characters
- At least 1 uppercase: A-Z
- At least 1 lowercase: a-z
- At least 1 digit: 0-9
- At least 1 special: !@#$%^&*(),.?":{}|<>

Examples:
- `SecurePass123!` ✓
- `password123` ✗ (no uppercase, no special char)
- `Pass!` ✗ (too short)
- `ALLCAPS123!` ✗ (no lowercase)

### Username
- 3-20 characters
- Allowed: a-z, A-Z, 0-9, _, -
- No spaces or special characters
- Blocked words: Explicit/abusive content

Examples:
- `john_doe` ✓
- `user123` ✓
- `jo` ✗ (too short)
- `john doe` ✗ (contains space)

## Security Features

✅ **Email Verification**
- Prevents fake email registrations
- 5-minute OTP expiry
- 30-second rate limiting

✅ **Strong Passwords**
- Enforces password complexity
- Prevents dictionary attacks
- Better protection against brute force

✅ **Clean Usernames**
- Prevents inappropriate usernames
- Professional environment

✅ **Rate Limiting**
- Prevents OTP spam/brute force
- 30-second cooldown between requests

✅ **Secure Storage**
- No hardcoded credentials
- Environment variables only
- OTP never logged

❌ **Things NOT to do**
- Don't commit `.env` file
- Don't share app passwords
- Don't print OTP to console (already prevented)
- Don't reuse passwords across services

## Troubleshooting

### "Email configured: No"
**Problem:** Environment variables not loaded
**Solution:**
1. Create `.env` file in project root
2. Add `EMAIL` and `APP_PASSWORD`
3. Restart backend

### "Failed to send OTP" Error
**Possible causes:**
1. Email credentials incorrect
2. Gmail 2FA not enabled
3. App password expired (regenerate)
4. Email not configured in .env

**Solution:**
1. Verify Gmail credentials
2. Go to https://myaccount.google.com/apppasswords
3. Regenerate app password if needed
4. Check .env file is in root directory

### OTP Never Arrives
1. Check spam/junk folder
2. Verify email address is correct
3. Check backend logs for errors
4. Wait 2 minutes before checking (SMTP can be slow)

### Password Validation Fails
**Ensure password has:**
- [ ] At least 8 characters
- [ ] At least 1 uppercase (A-Z)
- [ ] At least 1 lowercase (a-z)
- [ ] At least 1 number (0-9)
- [ ] At least 1 special character (!@#$%^&*(),.?":{}|<>)

Example strong password: `MySecurePass123!`

## Security Checklist

- [ ] `.env` file created and filled with credentials
- [ ] `.env` added to `.gitignore`
- [ ] Backend started without errors
- [ ] Email shows "configured: Yes"
- [ ] Test signup with valid email works
- [ ] OTP arrives in inbox
- [ ] OTP verification succeeds
- [ ] User logged in automatically
- [ ] Password recovery works
- [ ] Invalid credentials rejected

## Files Modified

1. **backend.py** - Complete rewrite
   - Removed summarize/translate
   - Added OTP email system
   - Added validation functions
   - Added rate limiting

2. **database.py** - Schema and functions updated
   - Updated OTP table
   - Added new functions
   - Added type hints

3. **src/pages/AuthPage.tsx** - Complete rewrite
   - Added signup OTP flow
   - Added validation messages
   - Improved UX

4. **src/lib/store.ts** - New functions added
   - `signupRequestOtp()`
   - `signupVerifyOtp()`
   - Updated `requestOtp()`

5. **src/pages/NotesPage.tsx** - Cleanup
   - Removed summarize button
   - Removed translate button
   - Removed language selector

6. **.env.example** - New file
   - Template for environment variables
   - Instructions for Gmail setup

## Next Steps

1. Set up environment variables
2. Start backend server
3. Test signup flow
4. Test password recovery
5. Monitor email delivery
6. Deploy to production (set .env on server)

## Support

If you encounter issues:
1. Check error messages in backend console
2. Verify .env file exists and has correct credentials
3. Check Gmail app password is correct
4. Look for OTP in spam folder
5. Check internet connection for email delivery

---

**Version:** 2.0.0 (OTP & Security Implementation)
**Last Updated:** 2024
