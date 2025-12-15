import { SimpleGrid, Box, Image, Text, Heading, Spinner, Center } from '@chakra-ui/react';
import { Link } from 'react-router-dom';
import { useQuery } from 'react-query';
import apiClient from '../api/client';

const Products = () => {
  const { data: products, isLoading } = useQuery('products', async () => {
    const response = await apiClient.get('/products');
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
    <Box p={4}>
      <Heading mb={6}>Products</Heading>
      <SimpleGrid columns={{ base: 1, md: 3 }} spacing={10}>
        {products?.map((product: any) => (
          <Box
            key={product.id}
            borderWidth="1px"
            borderRadius="lg"
            overflow="hidden"
            p={4}
            as={Link}
            to={`/products/${product.id}`}
            _hover={{ shadow: 'md' }}
          >
            <Image
              src={product.image_url || 'https://via.placeholder.com/150'}
              alt={product.name}
              height="200px"
              objectFit="cover"
              mb={4}
            />
            <Heading size="md" mb={2}>
              {product.name}
            </Heading>
            <Text color="teal.600" fontSize="xl" mb={2}>
              ${product.price}
            </Text>
            <Text>{product.description}</Text>
          </Box>
        ))}
      </SimpleGrid>
    </Box>
  );
};

export default Products;
