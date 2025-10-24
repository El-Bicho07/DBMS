// Auto-hide messages after 3 seconds
document.addEventListener('DOMContentLoaded', function(){
  setTimeout(function(){
    const msgs = document.querySelectorAll('#messages .alert');
    msgs.forEach(m=> { if(m.classList.contains('show')) m.classList.remove('show'); m.style.display='none'; });
  }, 3000);

  // Confirmation dialogs for .confirm-delete links
  document.querySelectorAll('.confirm-delete').forEach(function(btn){
    btn.addEventListener('click', function(e){
      // If the element is a link to a delete page, allow server-side confirmation page; otherwise, ask confirm.
      const href = btn.getAttribute('href');
      if (href && href.endsWith('/delete/')) {
        // Let server confirmation page handle deletion - do nothing
      } else {
        if(!confirm('Are you sure?')) e.preventDefault();
      }
    });
  });
});
