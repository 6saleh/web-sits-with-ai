import { useParams } from 'react-router-dom';
import { Box, Heading, Text, Image, Button, useToast, Spinner, Center } from '@chakra-ui/react';
import { useQuery } from 'react-query';
import apiClient from '../api/client';
import { useAuth } from '../context/AuthContext';
import { useCart } from '../hooks/useCart';

const ProductDetail = () => {
  const { id } = useParams();
  const { isAuthenticated } = useAuth();
  const { addToCart } = useCart();
  const toast = useToast();

  const { data: product, isLoading } = useQuery(['product', id], async () => {
    const response = await apiClient.get(`/products/${id}`);
    return response.data;
  });

  const handleAddToCart = () => {
    if (!isAuthenticated) {
      toast({
        title: 'Please login to add items to cart',
        status: 'warning',
        duration: 3000,
        isClosable: true,
      });
      return;
    }

    addToCart(product);
    toast({
      title: 'Added to cart',
      description: `${product.name} has been added to your cart`,
      status: 'success',
      duration: 3000,
      isClosable: true,
    });
  };

  if (isLoading) {
    return (
      <Center h="200px">
        <Spinner size="xl" />
      </Center>
    );
  }

  return (
    <Box p={4} maxW="1200px" mx="auto">
      <Box display="flex" flexDirection={{ base: 'column', md: 'row' }} gap={8}>
        <Box flex={1}>
          <Image
            src={product.image_url || 'https://via.placeholder.com/400'}
            alt={product.name}
            borderRadius="md"
            objectFit="cover"
            maxH="400px"
            w="full"
          />
        </Box>
        <Box flex={1}>
          <Heading mb={4}>{product.name}</Heading>
          <Text fontSize="2xl" color="teal.600" mb={4}>
        ${product.price}
      </Text>
      <Text mb={6}>{product.description}</Text>
      <Button
        colorScheme="teal"
        size="lg"
        onClick={handleAddToCart}
        disabled={product.stock <= 0}
      >
        {product.stock > 0 ? 'Add to Cart' : 'Out of Stock'}
      </Button>
      {product.stock > 0 && (
        <Text mt={2} color="gray.500">
          {product.stock} available in stock
        </Text>
      )}
    </Box>
  </Box>
</Box>
