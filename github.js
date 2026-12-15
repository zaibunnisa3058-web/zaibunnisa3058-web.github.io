// A local copy has the profile link and the downloadable calculations.
// Add the source folder link when the portfolio is hosted on GitHub Pages.
const sourceLink = document.querySelector('#github-code');
if (sourceLink && location.hostname.toLowerCase() === 'zaibunnisa3058-web.github.io') {
  sourceLink.href = 'https://github.com/zaibunnisa3058-web/zaibunnisa3058-web.github.io/tree/main/code';
  sourceLink.hidden = false;
}
