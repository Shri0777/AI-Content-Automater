"""Link Facebook Pages and post photos to them with Meta's Graph API.

The user approves our app with Facebook Login, then we swap their short-lived
token for a long-lived one and ask which Pages they manage. Each Page has its
own Page token; Meta's docs say Page tokens made from a long-lived user token
have no expiry date (they stop working only in special cases, such as a
password change). So there is nothing to refresh: a refused token marks the
account "needs_reauth" when the next post is sent.

Instagram is not linked here yet: Meta downloads Instagram images from a
public address and needs JPEG files (see plan.md, Phase 4 notes).

Comment replies (publishing/comment_replies.py): a Page's post comments are
read with GET /<post id>/comments, and a comment is answered privately with
POST /<page id>/messages, {"recipient": {"comment_id"}, "message": {"text"}}.
Meta allows one private message per comment, within 7 days of it, and only
with the pages_messaging permission; until Meta's app review grants
Advanced Access, it only reaches people with a role on the app.

Docs (checked 2026-11-17), on developers.facebook.com/docs:
- facebook-login/guides/advanced/manual-flow
- facebook-login/guides/access-tokens/get-long-lived
- graph-api/reference/page/photos
Checked 2026-12-02: messenger-platform/discovery/private-replies,
graph-api/reference/object/comments and graph-api/reference/page/messages.
"""

from urllib.parse import urlencode

from django.conf import settings

from core import web
from core.errors import ProviderError
from newsroom.feeds import parse_date
from social.publishers import Publisher, access_token_of, read_answer

DIALOG_URL = "https://www.facebook.com/v27.0/dialog/oauth"
SCOPES = "pages_show_list,pages_manage_posts,pages_read_engagement,pages_messaging"
# Asked for so a Page can answer comments privately (comment replies).
MESSAGING_SCOPE = "pages_messaging"
# How many of a post's newest comments one check reads.
COMMENTS_PER_CHECK = 100


def graph_url(path, params):
    """Return the full address of a Graph API path with its query values."""
    return f"{settings.SOCIAL_API_URLS['facebook']}{path}?{urlencode(params)}"


def get_user_token(app, code, redirect_uri):
    """Swap the approval code for a long-lived user token, as the app."""
    app_params = {"client_id": app["client_id"], "client_secret": app["client_secret"]}
    params = {"redirect_uri": redirect_uri, "code": code}
    params.update(app_params)
    answer = web.get_json(graph_url("/oauth/access_token", params), {})
    short_token = read_answer(answer, ["access_token"], "Facebook")
    params = {"grant_type": "fb_exchange_token", "fb_exchange_token": short_token}
    params.update(app_params)
    answer = web.get_json(graph_url("/oauth/access_token", params), {})
    return read_answer(answer, ["access_token"], "Facebook")


def page_to_account(page):
    """Turn one Page from /me/accounts into a found account."""
    return {
        "external_id": read_answer(page, ["id"], "Facebook"),
        "display_name": page.get("name", "Facebook Page"),
        "network": "facebook",
        "access_token": read_answer(page, ["access_token"], "Facebook"),
        "expires_in": None,
        "scopes": SCOPES,
    }


class FacebookPublisher(Publisher):
    """Posts the poster with its caption to a Facebook Page."""

    uses_oauth = True
    supports_comment_replies = True

    def authorization_url(self, state, code_challenge, redirect_uri):
        """Return Facebook's approval page. Facebook Login has no PKCE here."""
        params = {
            "client_id": self.app["client_id"],
            "redirect_uri": redirect_uri,
            "state": state,
            "scope": SCOPES,
            "response_type": "code",
        }
        return f"{DIALOG_URL}?{urlencode(params)}"

    def finish_link(self, code, code_verifier, redirect_uri):
        """Return every Page the user manages where they may create posts."""
        user_token = get_user_token(self.app, code, redirect_uri)
        url = graph_url("/me/accounts", {"access_token": user_token})
        pages = read_answer(web.get_json(url, {}), ["data"], "Facebook")
        accounts = []
        for page in pages:
            if "CREATE_CONTENT" in page.get("tasks", []):
                accounts.append(page_to_account(page))
        if not accounts:
            raise ProviderError(
                "None of your Facebook Pages let you create posts through this app."
            )
        return accounts

    def publish(self, account, content):
        """Upload the poster as a Page photo with the caption; return the post id."""
        url = f"{settings.SOCIAL_API_URLS['facebook']}/{account.external_id}/photos"
        form = {"caption": content.caption, "access_token": access_token_of(account)}
        files = {"source": ("poster.png", content.image_bytes, "image/png")}
        answer = web.post_files(url, {}, form, files)
        return answer.get("post_id") or read_answer(answer, ["id"], "Facebook")

    def can_reply_privately(self, account):
        """Return True if the Page was linked with leave to send messages
        (Pages linked before comment replies existed must be linked again)."""
        return MESSAGING_SCOPE in account.scopes.split(",")

    def fetch_comments(self, account, external_id):
        """Return the post's comments, every level, newest last."""
        params = {
            "filter": "stream",
            "fields": "id,message,created_time",
            "limit": COMMENTS_PER_CHECK,
            "access_token": access_token_of(account),
        }
        answer = web.get_json(graph_url(f"/{external_id}/comments", params), {})
        comments = []
        for comment in read_answer(answer, ["data"], "Facebook"):
            comments.append(
                {
                    "id": read_answer(comment, ["id"], "Facebook"),
                    "text": comment.get("message", ""),
                    "created_at": parse_date(comment.get("created_time")),
                }
            )
        return comments

    def send_private_reply(self, account, comment_id, text):
        """Answer the comment with one private Messenger message from the Page."""
        url = graph_url(
            f"/{account.external_id}/messages",
            {"access_token": access_token_of(account)},
        )
        body = {"recipient": {"comment_id": comment_id}, "message": {"text": text}}
        answer = web.post_json(url, {}, body)
        return read_answer(answer, ["message_id"], "Facebook")
