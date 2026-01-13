# Security Guidelines

## 🔒 Secret Management

### Environment Variables
All sensitive configuration should be provided via environment variables. Never commit:
- `.env` files (use `.env.example` as template)
- API keys
- Database passwords
- Secret keys
- Tokens

### Default Values
The project includes default values for development only:
- Database password: `trend_stock_pass` (CHANGE IN PRODUCTION)
- Default SECRET_KEY is generated (CHANGE IN PRODUCTION)

### Production Checklist
Before deploying to production:

1. **Set Strong Secrets:**
   ```bash
   export SECRET_KEY="$(openssl rand -hex 32)"
   export POSTGRES_PASSWORD="$(openssl rand -base64 32)"
   ```

2. **Use Environment Variables:**
   - Never hardcode secrets in code
   - Use `.env` file (not committed to git)
   - Use secret management services in production

3. **Review Default Passwords:**
   - Change all default passwords in `docker-compose.yml`
   - Use strong, unique passwords
   - Rotate passwords regularly

4. **Secure Database:**
   - Use strong PostgreSQL passwords
   - Restrict database access
   - Use SSL/TLS connections

5. **API Security:**
   - Enable rate limiting
   - Use HTTPS in production
   - Implement API key authentication
   - Validate all inputs

## 🛡️ Security Best Practices

- ✅ All secrets use environment variables
- ✅ `.env` files are in `.gitignore`
- ✅ Default values are for development only
- ✅ Code uses `os.getenv()` for configuration
- ✅ Docker uses `${}` variable substitution

## ⚠️ Important Notes

- Default passwords in `docker-compose.yml` are for development
- Always change defaults before production deployment
- Never commit `.env` files or actual secrets
- Review `.gitignore` to ensure secrets are excluded
