import hashlib
import os
import random
import string
from time import time
from jwt.utils import base64url_encode
from flask import Flask, request, redirect, session, url_for
from flask.json import jsonify
from requests_oauthlib import OAuth2Session

# base_url = "https://par0.usahomeloans.us"  # prod
base_url = "http://host.docker.internal:4566/restapis/c89sbq5e2u/ags-c89sbq5e2u-api/_user_request_"  # ls
url = f"{base_url}/login"

app = Flask(__name__)

# client_id = "d7f7e971-9a78-5c11-8bee-099732049762"  # prod
client_id = "123-123-123-123"  # LS
client_secret = None
authorization_base_url = f'{base_url}/authorize'
token_url = f'{base_url}/oauth/token'
refresh_url = token_url
# generate the code_verifier
code_verifier = ''.join(random.choices(string.ascii_letters + string.digits + '-._~', k=43))
code_challenge = base64url_encode(hashlib.sha256(code_verifier.encode()).digest())


@app.route("/")
def demo():
    """Step 1: User Authorization.

    Redirect the user/resource owner to the OAuth provider (i.e. par0)
    using a URL with a few key OAuth parameters.
    """
    par0 = OAuth2Session(client_id, scope="openid profile email offline_access")
    par0.redirect_uri = 'http://127.0.0.1:5000/callback'
    authorization_url, state = par0.authorization_url(authorization_base_url,
                                                      code_challenge=code_challenge,
                                                      code_challenge_method='S256',
                                                      # code_challenge=code_verifier,
                                                      # code_challenge_method='plain',
                                                      access_type="offline",
                                                      nonce="only_one"
                                                      )

    # State is used to prevent CSRF, keep this for later.
    session['oauth_state'] = state
    return redirect(authorization_url)


# Step 2: User authorization, this happens on the provider.

@app.route("/callback", methods=["GET"])
def callback():
    """ Step 3: Retrieving an access token.

    The user has been redirected back from the provider to your registered
    callback URL. With this redirection comes an authorization code included
    in the redirect URL. We will use that to obtain an access token.
    """

    par0 = OAuth2Session(client_id, state=session['oauth_state'])
    token = par0.fetch_token(token_url,
                             # client_secret=client_secret,
                             code_verifier=code_verifier,
                             authorization_response=request.url
                             )

    # At this point you can fetch protected resources but lets save
    # the token and show how this is done from a persisted token
    # in /profile.
    session['oauth_token'] = token

    return redirect(url_for('.profile'))


@app.route("/automatic_refresh", methods=["GET"])
def automatic_refresh():
    """Refreshing an OAuth 2 token using a refresh token.
    """
    token = session['oauth_token']

    # We force an expiration by setting expired at in the past.
    # This will trigger an automatic refresh next time we interact with
    # Googles API.
    token['expires_at'] = time() - 10

    extra = {
        'client_id': client_id,
        # 'client_secret': client_secret,
    }

    def token_updater(token):
        session['oauth_token'] = token

    par0 = OAuth2Session(client_id,
                         token=token,
                         auto_refresh_kwargs=extra,
                         auto_refresh_url=refresh_url,
                         token_updater=token_updater)

    # Trigger the automatic refresh
    jsonify(par0.get(f'{base_url}/secure').json())
    return jsonify(session['oauth_token'])


@app.route("/manual_refresh", methods=["GET"])
def manual_refresh():
    """Refreshing an OAuth 2 token using a refresh token.
    """
    token = session['oauth_token']
    print(token)
    extra = {
        'client_id': client_id,
        # 'client_secret': client_secret,
    }

    par0 = OAuth2Session(client_id, token=token)
    session['oauth_token'] = par0.refresh_token(refresh_url, token["refresh_token"], client_id=client_id)
    return jsonify(session['oauth_token'])


# @app.route("/validate", methods=["GET"])
# def validate():
#     """Validate a token with the OAuth provider Google.
#     """
#     token = session['oauth_token']
#
#     # Defined at https://developers.google.com/accounts/docs/OAuth2LoginV1#validatingtoken
#     validate_url = ('https://www.googleapis.com/oauth2/v1/tokeninfo?'
#                     'access_token=%s' % token['access_token'])
#
#     # No OAuth2Session is needed, just a plain GET request
#     return jsonify(requests.get(validate_url).json())


@app.route("/profile", methods=["GET"])
def profile():
    """Fetching a protected resource using an OAuth 2 token.
    """
    par0 = OAuth2Session(client_id, token=session['oauth_token'])
    return jsonify(par0.get(f'{base_url}/userinfo').json())


if __name__ == "__main__":
    # This allows us to use a plain HTTP callback
    os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = "1"

    app.secret_key = os.urandom(24)
    app.run(host='127.0.0.1', debug=True)
