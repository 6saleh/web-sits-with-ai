<template>
  <div class="p-6">
    <h1 class="text-2xl font-bold mb-4">eCommerce — Demo</h1>

    <div class="mb-4">
      <button @click="ping" class="px-4 py-2 bg-blue-500 text-white rounded">Ping backend</button>
      <span class="ml-3">{{ pingResult }}</span>
    </div>

    <div>
      <button @click="loadProducts" class="px-4 py-2 bg-green-500 text-white rounded">Load products</button>
    </div>

    <ul v-if="products.length" class="mt-4">
      <li v-for="p in products" :key="p.id" class="mb-3 p-3 border rounded">
        <div class="font-semibold">{{ p.name }} — ${{ p.price }}</div>
        <div class="text-sm text-gray-600">{{ p.description }}</div>
      </li>
    </ul>
  </div>
</template>

<script>
export default {
  data() {
    return {
      pingResult: '',
      products: []
    }
  },
  methods: {
    async ping() {
      try {
        const res = await fetch('http://localhost:8080/ping') // when running locally
        const data = await res.json()
        this.pingResult = data.message
      } catch (err) {
        this.pingResult = 'error'
        console.error(err)
      }
    },
    async loadProducts() {
      try {
        const res = await fetch('http://localhost:8080/products')
        this.products = await res.json()
      } catch (err) {
        console.error(err)
      }
    }
  }
}
</script>

<style>
/* فقط تنسيق بسيط (يمكن استبداله بتايلويند بالكامل) */
</style>
