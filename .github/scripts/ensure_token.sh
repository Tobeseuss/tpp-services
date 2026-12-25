#!/usr/bin/env bash
# اطمینان از وجود توکن گیتهاب — ابتدای هر جلسه اجرا شود:  bash /home/z/my-project/scripts/ensure_token.sh
# توکن در ۴ مکان افزونه‌گو ذخیره شده؛ اگر مکان اصلی (.secrets/github_token) با ریست محیط پاک شده باشد،
# این اسکریپت خودکار از پشتیبان‌ها بازمی‌گرداند (بدون پرسیدن مجدد از کاربر).
set -e
MAIN=/home/z/my-project/.secrets/github_token
BAKS=(
  /home/z/my-project/scripts/.github_token_bak
  /home/z/my-project/.github_token_reserve
)
# پشتیبان چهارم: git config ریپو (tpp.github-token)
GITCFG=$(git -C /home/z/my-project/tpp-services config --get tpp.github-token 2>/dev/null || true)

# اگر مکان اصلی سالم است، کاری نکن
if [ -s "$MAIN" ]; then
  chmod 600 "$MAIN" 2>/dev/null || true
  echo "TOKEN OK: $MAIN"
  exit 0
fi

mkdir -p "$(dirname "$MAIN")"
for b in "${BAKS[@]}"; do
  if [ -s "$b" ]; then
    mkdir -p /home/z/my-project/.secrets
    cp "$b" "$MAIN"; chmod 700 /home/z/my-project/.secrets; chmod 600 "$MAIN"
    echo "TOKEN RESTORED from $b"
    exit 0
  fi
done

if [ -n "$GITCFG" ]; then
  mkdir -p /home/z/my-project/.secrets
  printf '%s' "$GITCFG" > "$MAIN"; chmod 700 /home/z/my-project/.secrets; chmod 600 "$MAIN"
  echo "TOKEN RESTORED from git config (tpp.github-token)"
  exit 0
fi

echo "TOKEN MISSING — همه پشتیبان‌ها هم پاک شده‌اند؛ از کاربر توکن جدید بخواهید."
exit 1
