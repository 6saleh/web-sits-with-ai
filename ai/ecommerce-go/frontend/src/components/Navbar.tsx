import { Flex, Box, Link, Button, useColorModeValue, Heading, Spacer } from '@chakra-ui/react';
import { Link as RouterLink } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const Navbar = () => {
  const { user, logout, isAuthenticated } = useAuth();

  return (
    <Box bg={useColorModeValue('gray.100', 'gray.900')} px={4}>
      <Flex h={16} alignItems="center" justifyContent="space-between">
        <Box>
          <Heading size="md" as={RouterLink} to="/">
            eCommerce
          </Heading>
        </Box>
        <Spacer />
        <Flex alignItems="center">
          <Link as={RouterLink} to="/products" px={2}>
            Products
          </Link>
          {isAuthenticated && (
            <>
              <Link as={RouterLink} to="/cart" px={2}>
                Cart
              </Link>
              <Link as={RouterLink} to="/orders" px={2}>
                Orders
              </Link>
            </>
          )}
          <Spacer />
          {isAuthenticated ? (
            <>
              <Box px={2}>{user?.username}</Box>
              <Button onClick={logout} ml={4}>
                Logout
              </Button>
            </>
          ) : (
            <>
              <Button as={RouterLink} to="/login" colorScheme="teal" variant="outline" ml={4}>
                Login
              </Button>
              <Button as={RouterLink} to="/register" colorScheme="teal" ml={4}>
                Register
              </Button>
            </>
          )}
        </Flex>
      </Flex>
    </Box>
  );
};

export default Navbar;
