import { Box, Heading, Text, VStack, HStack, Button, Spinner, Center, useToast } from '@chakra-ui/react';
import { useQuery, useMutation, useQueryClient } from 'react-query';
import apiClient from '../api/client';
import { useCart } from '../hooks/useCart';

const Cart = () => {
  const { cartItems, removeFromCart, clearCart } = useCart();
  const queryClient = useQueryClient();
  const toast = useToast();

  const { data: products, isLoading } = useQuery(['products', cartItems], async () => {
    if (cartItems.length === 0) return [];
    const response = await apiClient.get('/products');
    return response.data.filter((product: any) => 
      cartItems.some((item) => item.id === product.id)
    );
  });

  const createOrderMutation = useMutation(
    async () => {
      const items = cartItems.map((item) => ({
        product_id: item.id,
        quantity: item.quantity,
      }));
      return apiClient.post('/orders', { items });
    },
    {
      onSuccess: () => {
        queryClient.invalidateQueries('orders');
        clearCart();
        toast({
          title: 'Order created successfully',
          status: 'success',
          duration: 3000,
          isClosable: true,
        });
      },
      onError: () => {
        toast({
          title: 'Failed to create order',
          status: 'error',
          duration: 3000,
          isClosable: true,
        });
      },
    }
  );

  const total = products?.reduce((sum: number, product: any) => {
    const cartItem = cartItems.find((item) => item.id === product.id);
    return sum + product.price * (cartItem?.quantity || 1);
  }, 0);

  if (isLoading) {
    return (
      <Center h="200px">
        <Spinner size="xl" />
      </Center>
    );
  }

  return (
    <Box p={4} maxW="1200px" mx="auto">
      <Heading mb={6}>Your Cart</Heading>
      {products?.length === 0 ? (
        <Text>Your cart is empty</Text>
      ) : (
        <VStack spacing={6} align="stretch">
          {products?.map((product: any) => {
            const cartItem = cartItems.find((item) => item.id === product.id);
            return (
              <Box
                key={product.id}
                borderWidth="1px"
                borderRadius="lg"
                p={4}
                display="flex"
                justifyContent="space-between"
                alignItems="center"
              >
                <Box>
                  <Heading size="md">{product.name}</Heading>
                  <Text>${product.price} x {cartItem?.quantity || 1}</Text>
                  <Text>Subtotal: ${product.price * (cartItem?.quantity || 1)}</Text>
                </Box>
                <Button
                  colorScheme="red"
                  onClick={() => removeFromCart(product.id)}
                >
                  Remove
                </Button>
              </Box>
            );
          })}
          <Box textAlign="right" mt={4}>
            <Heading size="md">Total: ${total?.toFixed(2)}</Heading>
            <Button
              colorScheme="teal"
              mt={4}
              size="lg"
              onClick={() => createOrderMutation.mutate()}
              isLoading={createOrderMutation.isLoading}
              disabled={products?.length === 0}
            >
              Checkout
            </Button>
          </Box>
        </VStack>
      )}
    </Box>
  );
};

export default Cart;
