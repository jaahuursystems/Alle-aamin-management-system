/* Settings for THIS shop's copy of the app (Alla Aamin Pharmacy).
   API_URL = the Apps Script web app address (Deploy > Manage deployments > Web app URL, ends with /exec).
   When you update the script, use "Manage deployments > Edit > New version" so this address never changes.
   APP_KEY = a short name that keeps this app's saved data apart from other shops' apps on the same web address.
   BRAND   = what shows before the first login; after that the owner changes name, logo and colours in Settings. */
window.POS_CONFIG = {
  API_URL: 'https://script.google.com/macros/s/AKfycbzepDrGh_2xOWbtIJUKOKbqdV2F6KebsJ3mdMKdI3Uc7pXe3VFqhId_eNCvAsEmI5j8/exec',
  APP_KEY: 'aam',
  BRAND: { name: 'Alla Aamin Pharmacy', theme: 'teal' }
};
