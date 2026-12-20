library IEEE;
use IEEE.STD_LOGIC_1164.ALL;

entity JumpLogic is
    Port ( Opcode : in  STD_LOGIC_VECTOR (5 downto 0);
           Funct  : in  STD_LOGIC_VECTOR (5 downto 0);
           JumpOut : out STD_LOGIC;
           JumpReg : out STD_LOGIC);
end JumpLogic;

architecture Behavioral of JumpLogic is
begin
    process(Opcode, Funct)
    begin
        JumpOut <= '0';
        JumpReg <= '0';

        if Opcode = "000010" then -- j (Jump)
            JumpOut <= '1';
            JumpReg <= '0';
        elsif Opcode = "000011" then -- jal
            JumpOut <= '1';
            JumpReg <= '0';
        elsif Opcode = "000000" and Funct = "001000" then -- jr
            JumpOut <= '1';
            JumpReg <= '1';
        end if;
    end process;
end Behavioral;
