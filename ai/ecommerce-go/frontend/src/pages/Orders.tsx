import { Box, Heading, VStack, Text, Spinner, Center, Badge } from '@chakra-ui/react';
import { useQuery } from 'react-query';
import apiClient from '../api/client';

const Orders = () => {
  const { data: orders, isLoading } = useQuery('orders', async () => {
    const response = await apiClient.get('/orders');
    return response.data;
  });

  if (isLoading) {
    return (
      <Center h="200px">
        <Spinner size="xl" />
      </Center>
    );
  }

  return (
    <Box p={4} maxW="1200px" mx="auto">
      <Heading mb={6}>Your Orders</Heading>
      {orders?.length === 0 ? (
        <Text>You have no orders yet</Text>
      ) : (
        <VStack spacing={6} align="stretch">
          {orders?.map((order: any) => (
            <Box key={order.id} borderWidth="1px" borderRadius="lg" p={4}>
              <Box display="flex" justifyContent="space-between" mb={4}>
                <Text fontWeight="bold">Order #{order.id}</Text>
                <Box>
                  <Badge
                    colorScheme={
                      order.status === 'completed' ? 'green' : 
                      order.status === 'cancelled' ? 'red' : 'yellow'
                    }
                    fontSize="md"
                  >
                    {order.status}
                  </Badge>
                  <Text fontSize="sm" color="gray.500">
                    {new Date(order.created_at).toLocaleString()}
                  </Text>
                </Box>
              </Box>
              <Text fontSize="xl" mb={2}>
                Total: ${order.total.toFixed(2)}
              </Text>
              <VStack align="stretch" mt={4}>
                {order.items.map((item: any) => (
                  <Box key={item.id} borderBottomWidth="1px" py={2}>
                    <Text>
                      Product ID: {item.product_id} - {item.quantity} x ${item.price.toFixed(2)}
                    </Text>
                  </Box>
                ))}
              </VStack>
            </Box>
          ))}
        </VStack>
      )}
    </Box>
  );
};

export default Orders;
