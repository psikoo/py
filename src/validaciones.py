
NIF_LETRAS = 'TRWAGMYFPDXBNJZSQVHLCKE' 

def validar_nif_nie(identificador):
    """
    Valida el NIF (8 dígitos + 1 letra) o NIE (X/Y/Z + 7 dígitos + 1 letra) español. 
    Se utiliza la misma fórmula de módulo 23.
    """
    identificador = identificador.strip().upper()
    
    if len(identificador) != 9:
        return False, "El NIF/NIE debe tener 9 caracteres."
        
    letra_control_input = identificador[-1]
    
    if identificador.startswith(('X', 'Y', 'Z')):
        if identificador.startswith('X'):
            numero_base = '0' + identificador[1:-1]
        elif identificador.startswith('Y'):
            numero_base = '1' + identificador[1:-1]
        elif identificador.startswith('Z'):
            numero_base = '2' + identificador[1:-1]
    
    elif identificador[:-1].isdigit():
        numero_base = identificador[:-1]
    
    else:
        return False, "Formato de NIF/NIE incorrecto (letras iniciales o cuerpo numérico)."

    try:
        numero_entero = int(numero_base)
        
        resto = numero_entero % 23
        
        letra_calculada = NIF_LETRAS[resto]

        if letra_calculada == letra_control_input:
            return True, "NIF/NIE válido."
        else:
            return False, f"Dígito de control incorrecto. Debería ser {letra_calculada}."

    except ValueError:
        return False, "El componente numérico no es un número válido."

def validar_naf(naf):
    """Valida el Número de Afiliación a la Seguridad Social (NAF)."""
    naf_clean = naf.replace('/', '').strip()
    if len(naf_clean) != 12 or not naf_clean.isdigit():
        return False, "El NAF debe tener 12 dígitos."
    
    A = naf_clean[:2]
    B = naf_clean[2:10] 
    C = naf_clean[10:]  

    a_int = int(A)
    b_int = int(B)

    if len(B) < 8: 
        dividendo = b_int + (a_int * 10000000)
    else: 
        dividendo = int(A + B)
    
    control_calculado = dividendo % 97

    control_calculado_str = f"{control_calculado:02d}"

    if control_calculado_str == C:
        return True, "NAF válido."
    else:
        return False, f"Dígito de control incorrecto. Debería ser {control_calculado_str}."


def validar_ccc(ccc):
    """
    Valida el Código de Cuenta Cliente (CCC - 20 dígitos) y calcula su IBAN asociado.
    Devuelve la validez, el IBAN calculado y un mensaje.
    """
    ccc_clean = ccc.replace(' ', '').strip()
    if len(ccc_clean) != 20 or not ccc_clean.isdigit():
        return False, None, "El CCC debe tener 20 dígitos."
    
    entidad = ccc_clean[0:4]   
    sucursal = ccc_clean[4:8]  
    dc_input = ccc_clean[8:10] 
    cuenta = ccc_clean[10:20] 

    ponderaciones_entidad = [4, 8, 5, 10]
    ponderaciones_sucursal = [9, 7, 3, 6]
    
    suma_entidad = sum(int(entidad[i]) * ponderaciones_entidad[i] for i in range(4))
    suma_sucursal = sum(int(sucursal[i]) * ponderaciones_sucursal[i] for i in range(4))
    
    suma_total_dc1 = suma_entidad + suma_sucursal
    
    resto_dc1 = suma_total_dc1 % 11
    
    dc1_calculado = 11 - resto_dc1
    
    if dc1_calculado == 10:
        dc1_calculado = 1
    elif dc1_calculado == 11:
        dc1_calculado = 0
        
    ponderaciones_dc2 = [1, 2, 4, 8, 5, 10, 9, 7, 3, 6]
    suma_dc2 = sum(int(cuenta[i]) * ponderaciones_dc2[i] for i in range(10))
    
    resto_dc2 = suma_dc2 % 11
    dc2_calculado = 11 - resto_dc2 
    if dc2_calculado == 10:
        dc2_calculado = 1
    elif dc2_calculado == 11:
        dc2_calculado = 0

    dc_calculado_str = str(dc1_calculado) + str(dc2_calculado)

    if dc_calculado_str != dc_input:
        return False, None, f"Dígitos de control (DD) del CCC incorrectos. Deberían ser {dc_calculado_str}."

    iban_base_string = ccc_clean + "142800"
    iban_base_int = int(iban_base_string)
    
    resto_97 = iban_base_int % 97
    
    dc_iban = 98 - resto_97
    
    dc_iban_str = f"{dc_iban:02d}"
    
    iban_calculado = "ES" + dc_iban_str + ccc_clean
    
    return True, iban_calculado, "CCC válido. IBAN calculado."

def calcular_salarios(salario_bruto_mes, numero_pagas):
    """
    Calcula el salario anual y la prorrata de pagas.
    """
    try:
        salario_mensual = float(salario_bruto_mes)
        num_pagas = int(numero_pagas)
        
        salario_anual = salario_mensual * num_pagas
        
        if num_pagas > 12:
            prorrata = salario_mensual * (num_pagas - 12) / 12
        else:
            prorrata = 0.0 
        return round(salario_anual, 2), round(prorrata, 2)
        
    except ValueError:
        return None, None