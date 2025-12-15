const API_URL = 'http://localhost:5000/api/products';
const token   = localStorage.getItem('token');

document.getElementById('loadBtn').addEventListener('click', async () => {
  const res = await fetch(API_URL, {
    headers: token ? { Authorization: `Bearer ${token}` } : {}
  });
  const products = await res.json();
  productList.innerHTML = '';
  products.forEach(p=>{
    const d=document.createElement('div');
    d.className='product-card';
    d.innerHTML=`<h2>${p.name}</h2><p>${p.price} ريال</p>`;
    productList.appendChild(d);
  });
});
