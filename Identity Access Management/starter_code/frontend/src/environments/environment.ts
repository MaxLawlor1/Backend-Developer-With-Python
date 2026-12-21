/* @TODO replace with your variables
 * ensure all variables on this page match your project
 */

export const environment = {
  production: false,
  apiServerUrl: 'http://127.0.0.1:5000', // the running FLASK api server url
  auth0: {
    url: 'dev-pcf2veq2z14e467s.us', // the auth0 domain prefix
    audience: 'udacity-coffee-shop', // the audience set for the auth0 app
    clientId: 'ITE5w5pA1OC1aWKdSQFpIcmUMzI6pfMj', // the client id generated for the auth0 app
    callbackURL: 'http://localhost:8100', // the base url of the running ionic application. 
  }
};
